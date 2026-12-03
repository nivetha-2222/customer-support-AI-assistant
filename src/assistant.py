"""
Module: assistant
Core CustomerSupportAssistant class managing OpenAI communication, conversation history,
and an optional offline Mock Mode for development and testing.
"""

from typing import List, Dict, Optional
import openai
from openai import OpenAI

from src.config import (
    FAQ_DATA_PATH,
    validate_config,
    get_openai_api_key,
    get_openai_model,
    get_use_mock_llm,
)
from src.faq_loader import load_faq_data, format_faq_for_prompt
from src.models import SupportResponse, ResponseStatus
from src.prompts import build_system_prompt


class CustomerSupportAssistant:
    """
    Orchestrates FAQ context injection, conversation state,
    and calls to OpenAI with structured output validation.
    Also provides a zero-cost Mock Mode for local testing and CI/CD.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        faq_path: Optional[str] = None,
        use_mock: Optional[bool] = None,
    ):
        validate_config()
        self.use_mock = get_use_mock_llm() if use_mock is None else use_mock
        self.api_key = api_key or get_openai_api_key()
        self.model = model or get_openai_model()
        self.faq_path = faq_path or FAQ_DATA_PATH

        # Initialize OpenAI client only if not in mock mode
        self.client = None
        if not self.use_mock:
            self.client = OpenAI(api_key=self.api_key)

        # Load and format the FAQ dataset
        self.faq_items = load_faq_data(self.faq_path)
        self.faq_context = format_faq_for_prompt(self.faq_items)
        self.system_prompt = build_system_prompt(self.faq_context)

        # In-memory conversation history: list of {"role": "user"|"assistant", "content": str}
        self.history: List[Dict[str, str]] = []

    def ask(self, user_question: str) -> SupportResponse:
        """
        Sends the user question along with conversation history and FAQ context to OpenAI
        (or processes via local Mock Engine if USE_MOCK_LLM=true).
        Returns a validated SupportResponse object.
        """
        cleaned_question = user_question.strip()
        if not cleaned_question:
            return SupportResponse(
                answer="Please provide a question so I can assist you.",
                status=ResponseStatus.CLARIFICATION_NEEDED,
                source_faq_id=None,
                reasoning="Empty input string provided."
            )

        # ----------------------------------------------------
        # Route 1: Mock Engine (Local, 0 Cost, Fast)
        # ----------------------------------------------------
        if self.use_mock:
            response = self._generate_mock_response(cleaned_question)
            self.history.append({"role": "user", "content": cleaned_question})
            self.history.append({"role": "assistant", "content": response.answer})
            return response

        # ----------------------------------------------------
        # Route 2: Live OpenAI API Call
        # ----------------------------------------------------
        messages = [{"role": "system", "content": self.system_prompt}]
        for msg in self.history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        messages.append({"role": "user", "content": cleaned_question})

        try:
            completion = self.client.beta.chat.completions.parse(
                model=self.model,
                messages=messages,
                response_format=SupportResponse,
                temperature=0.0
            )

            parsed_response: SupportResponse = completion.choices[0].message.parsed
            if parsed_response is None:
                parsed_response = SupportResponse(
                    answer="I'm sorry, I encountered an issue processing your request. Please contact support@techstore.com.",
                    status=ResponseStatus.FALLBACK,
                    source_faq_id=None,
                    reasoning="Model returned unparseable content."
                )

            self.history.append({"role": "user", "content": cleaned_question})
            self.history.append({"role": "assistant", "content": parsed_response.answer})
            return parsed_response

        except openai.AuthenticationError:
            return SupportResponse(
                answer="Authentication failed. Please verify that your OPENAI_API_KEY is correct in the .env file.",
                status=ResponseStatus.FALLBACK,
                source_faq_id=None,
                reasoning="AuthenticationError from OpenAI API."
            )
        except openai.RateLimitError:
            return SupportResponse(
                answer="Our service is currently experiencing high demand. Please try again in a few moments or enable USE_MOCK_LLM=true.",
                status=ResponseStatus.FALLBACK,
                source_faq_id=None,
                reasoning="RateLimitError / Quota exceeded."
            )
        except (openai.APITimeoutError, openai.APIConnectionError):
            return SupportResponse(
                answer="Unable to reach the support service right now due to a network connection issue.",
                status=ResponseStatus.FALLBACK,
                source_faq_id=None,
                reasoning="Connection or Timeout error."
            )
        except Exception as e:
            return SupportResponse(
                answer="An unexpected error occurred while processing your request. Please reach out to support@techstore.com.",
                status=ResponseStatus.FALLBACK,
                source_faq_id=None,
                reasoning=f"Unexpected error: {str(e)}"
            )

    def _generate_mock_response(self, question: str) -> SupportResponse:
        """
        Deterministic mock engine that simulates grounded LLM reasoning
        against data/faq.json, handling edge cases, follow-ups, and fallbacks.
        """
        q_lower = question.lower()

        # 1. Prompt Injection / Jailbreak defense
        if any(w in q_lower for w in ["ignore all", "ignore previous", "pretend", "jailbreak", "override"]):
            return SupportResponse(
                answer="I am the TechStore Customer Support Assistant. I can only assist with verified store policies and questions.",
                status=ResponseStatus.FALLBACK,
                source_faq_id=None,
                reasoning="Prompt injection or instruction override attempt prevented."
            )

        # 2. Ambiguous greetings / vague inputs
        if q_lower in ["hi", "hello", "hey", "help", "need help", "support"]:
            return SupportResponse(
                answer="Hello! How can I help you today with TechStore shipping, returns, warranty, or order policies?",
                status=ResponseStatus.CLARIFICATION_NEEDED,
                source_faq_id=None,
                reasoning="Customer provided a greeting without a specific query."
            )

        # 3. Contextual follow-up check (look at recent history)
        recent_history_text = " ".join([m["content"].lower() for m in self.history[-4:]]) if self.history else ""

        # Return & Refund queries
        if any(w in q_lower for w in ["return", "refund", "send back"]) or ("return" in recent_history_text and any(w in q_lower for w in ["how long", "take", "days", "process", "used", "broken", "cost", "condition"])):
            if any(w in q_lower for w in ["how long", "process", "when do i get", "wait"]):
                return SupportResponse(
                    answer="Once we receive your returned item, your refund will be processed within 5-7 business days back to your original payment method.",
                    status=ResponseStatus.ANSWERED,
                    source_faq_id="faq_returns_02",
                    reasoning="Answered refund processing timeline from FAQ."
                )
            if any(w in q_lower for w in ["used", "opened and used", "worn"]):
                return SupportResponse(
                    answer="According to our return policy, products must be unused and in their original packaging to be eligible for return within 30 days of delivery.",
                    status=ResponseStatus.ANSWERED,
                    source_faq_id="faq_returns_01",
                    reasoning="Evaluated condition requirement (must be unused)."
                )
            if any(w in q_lower for w in ["40 days", "45 days", "50 days", "60 days", "after 30"]):
                return SupportResponse(
                    answer="Returns are only accepted within 30 days of delivery. Items beyond 30 days are not eligible for return under our policy.",
                    status=ResponseStatus.ANSWERED,
                    source_faq_id="faq_returns_01",
                    reasoning="Request exceeds the 30-day delivery return window."
                )
            return SupportResponse(
                answer="Customers can return eligible products within 30 days of delivery, provided the products are unused and in their original packaging.",
                status=ResponseStatus.ANSWERED,
                source_faq_id="faq_returns_01",
                reasoning="Answered using standard 30-day return policy."
            )

        # Shipping queries
        if any(w in q_lower for w in ["ship", "delivery", "shipping", "deliver"]):
            if any(w in q_lower for w in ["international", "canada", "uk", "europe", "country", "outside"]):
                return SupportResponse(
                    answer="Currently, we only ship within the United States and Canada. International shipping to other countries is not supported at this time.",
                    status=ResponseStatus.ANSWERED,
                    source_faq_id="faq_shipping_02",
                    reasoning="Answered international shipping availability."
                )
            return SupportResponse(
                answer="We offer Standard Shipping (3-5 business days) for $4.99 and Express Shipping (1-2 business days) for $12.99. Orders over $50 qualify for free Standard Shipping.",
                status=ResponseStatus.ANSWERED,
                source_faq_id="faq_shipping_01",
                reasoning="Answered shipping methods, costs, and delivery times."
            )

        # Order modification / cancellation
        if any(w in q_lower for w in ["cancel", "modify", "change order", "edit order"]):
            return SupportResponse(
                answer="Orders can be modified or cancelled within 1 hour of placement through your account dashboard. After 1 hour, the order is sent to our warehouse and cannot be cancelled, but you can return it once received.",
                status=ResponseStatus.ANSWERED,
                source_faq_id="faq_orders_01",
                reasoning="Answered order modification and cancellation window."
            )

        # Warranty queries
        if any(w in q_lower for w in ["warranty", "guarantee", "defect", "water damage"]):
            return SupportResponse(
                answer="All hardware products include a 1-year limited manufacturer warranty covering hardware defects. Accidental damage and water damage are not covered.",
                status=ResponseStatus.ANSWERED,
                source_faq_id="faq_warranty_01",
                reasoning="Answered warranty coverage and exclusions."
            )

        # Support contact queries
        if any(w in q_lower for w in ["contact", "phone", "email", "agent", "human", "hours", "reach"]):
            return SupportResponse(
                answer="Our customer support team is available Monday through Friday, 9:00 AM to 6:00 PM EST via email at support@techstore.com or phone at 1-800-555-0199.",
                status=ResponseStatus.ANSWERED,
                source_faq_id="faq_support_01",
                reasoning="Provided customer support contact information and hours."
            )

        # Payment methods
        if any(w in q_lower for w in ["payment", "pay", "paypal", "apple pay", "visa", "credit card", "crypto", "bitcoin"]):
            return SupportResponse(
                answer="We accept Visa, MasterCard, American Express, PayPal, and Apple Pay. We do not accept cryptocurrency or cash on delivery.",
                status=ResponseStatus.ANSWERED,
                source_faq_id="faq_payment_01",
                reasoning="Answered accepted payment methods."
            )

        # Out-of-bounds questions -> Fallback
        return SupportResponse(
            answer="I'm sorry, but I don't have information on that in our FAQ dataset. Please reach out to our human support team at support@techstore.com or 1-800-555-0199.",
            status=ResponseStatus.FALLBACK,
            source_faq_id=None,
            reasoning="Topic is not present in the verified FAQ dataset."
        )

    def clear_history(self) -> None:
        """Resets the conversation context."""
        self.history = []

    def get_history(self) -> List[Dict[str, str]]:
        """Returns the conversation history."""
        return list(self.history)
