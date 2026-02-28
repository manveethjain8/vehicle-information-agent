import json
import re
from app.models.scraper_result import ScraperResult
from app.models.extraction_result import ExtractionResult
from pydantic import ValidationError

ALLOWED_ACTIONS = {
    "save_article",
    "reject_article"
}

class ExtractionService:
    def __init__(self, model, validator, memory_service, storage_service):
        """
        model = initialized LLM client
        """
        self.model = model
        self.validator = validator
        self.storage_service = storage_service
        self.memory_service = memory_service
        self.MAX_RETRIES = 3

    def build_prompt(self, article: ScraperResult) -> str:

        return f"""
            You are an autonomous vehicle intelligence agent.

            TASK:
            1. Extract vehicle information.
            2. Decide the correct ACTION.

            --------------------------------
            AVAILABLE ACTIONS:

            save_article
            → information will be validated and ready for storage.

            reject_article
            → article NOT about vehicle launch,
            facelift, rumor, or reveal.

            --------------------------------
            RULES:

            - Lawsuits, finance news, partnerships → reject_article
            - Spy shots → rumor
            - Official reveal → launch
            - Model update → facelift
            - Do NOT explain reasoning.
            - Output STRICT JSON ONLY.
            - No markdown.

            --------------------------------
            OUTPUT FORMAT:

            {{
            "action": "",
            "data": {{
                "event_type": "",
                "vehicle_name": "",
                "brand": "",
                "launch_date": "",
                "price": "",
                "battery_capacity": "",
                "range": "",
                "engine": "",
                "fuel_type": "",
                "segment": "",
                "summary": "",
                "target": ""
            }}
            }}

            --------------------------------
            ARTICLE TITLE:
            {article.title}

            ARTICLE CONTENT:
            {article.content[:6000]}
            """
    
    def extract_vehicle_data(
        self,
        article: ScraperResult
    ) -> ExtractionResult | None:

        attempts = 0
        data = None

        while attempts <= self.MAX_RETRIES:

            try:
                # --------------------------------------------------
                # FIRST ATTEMPT
                # --------------------------------------------------
                if attempts == 0:
                    prompt = self.build_prompt(article)
                    data = self._generate_raw(prompt)

                # --------------------------------------------------
                # RETRY ATTEMPT
                # --------------------------------------------------
                else:
                    print(f"[!] Retry attempt {attempts}")

                    data = self._retry_extraction(
                        article=article,
                        previous_output=data,
                        error_message="Previous extraction invalid or None"
                    )

                # --------------------------------------------------
                # GENERATION FAILED → RETRY
                # --------------------------------------------------
                if data is None:
                    attempts += 1
                    continue

                # --------------------------------------------------
                # EVENT TYPE DECISION (LLM AGENT STEP)
                # --------------------------------------------------

                action = str(data.get("action") or "").strip()
                payload = data.get("data") or {}

                if not action:
                    print("[X] No action returned by LLM")
                    attempts += 1
                    continue

                result = self._execute_tool(
                    action=action,
                    payload=payload,
                    article=article
                )

                if result:
                    return result


            except (
                json.JSONDecodeError,
                ValidationError,
                KeyError
            ) as e:

                print(
                    f"[X] Attempt {attempts + 1} failed:",
                    e
                )

            attempts += 1

        print("[X] Extraction permanently failed")
        return None
        
    def _generate_raw(self, prompt: str) -> dict | None:
        response = self.model.generate_content(prompt)

        text = getattr(response, "text", None)

        if not text:
            print("[X] Empty LLM response")
            return None

        text = text.strip()

        # ---- remove markdown fences ----
        text = re.sub(r"```json|```", "", text).strip()

        try:
            return json.loads(text)

        except json.JSONDecodeError:
            print("[X] Invalid JSON returned:")
            print(text[:500])
            return None
    
    def _retry_extraction(self, article, previous_output, error_message) -> dict | None:
        """
        Ask LLM to fix invalid extraction output.
        """

        retry_prompt = f"""

        The previous vehicle extraction result was invalid.

        Validation Error:
        {error_message}

        Previous Output:
        {previous_output}

        Fix the JSON.
        Return ONLY valid JSON.

        Article Title:
        {article.title}

        Article Content:
        {article.content[:6000]}
        """

        try:
            return self._generate_raw(retry_prompt)

        except Exception as e:
            print("[X] Retry generation failed:", e)
            return None
            
                
    def extract_all(self, articles):
        extracted = []

        for article in articles:
            result = self.extract_vehicle_data(article)

            if result:
                extracted.append(result)

        return extracted
    

    def _execute_tool(
        self,
        action: str,
        payload: dict,
        article: ScraperResult
    ):

        action = str(action).lower().strip()

        if action not in ALLOWED_ACTIONS:
            print("[X] Unknown action:", action)
            return None

        # -----------------------------
        # REJECT
        # -----------------------------
        if action == "reject_article":
            print("[✓] Rejected:", article.title)
            self.memory_service.mark_processed(article.link)
            return None

        # -----------------------------
        # SAVE ARTICLE
        # -----------------------------
        if action == "save_article":
            print("LLM decided to save")

            validated = self.validator.validate(
                data=payload,
                article=article
            )

            stored = self.storage_service.save_vehicle(
                validated
            )

            if stored:
                self.memory_service.mark_processed(
                    article.link
                )

            return validated