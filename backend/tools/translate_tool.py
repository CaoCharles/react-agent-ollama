"""
Translate Tool
翻譯工具
"""
from typing import Any, Dict, List
import logging

from tools.base import BaseTool

logger = logging.getLogger(__name__)


class TranslateTool(BaseTool):
    """
    Translation tool using deep-translator
    """
    
    @property
    def name(self) -> str:
        return "translate"
    
    @property
    def description(self) -> str:
        return "翻譯文字到指定語言"
    
    @property
    def usage(self) -> str:
        return "translate[文字,目標語言]"
    
    @property
    def examples(self) -> List[str]:
        return [
            "translate[Hello World,zh-TW]",
            "translate[你好世界,en]",
            "translate[おはようございます,zh-TW]"
        ]
    
    # Language code mapping
    LANG_ALIASES = {
        "中文": "zh-TW",
        "繁體中文": "zh-TW",
        "簡體中文": "zh-CN",
        "英文": "en",
        "日文": "ja",
        "韓文": "ko",
        "法文": "fr",
        "德文": "de",
        "西班牙文": "es",
        "traditional chinese": "zh-TW",
        "simplified chinese": "zh-CN",
        "chinese": "zh-TW",
        "english": "en",
        "japanese": "ja",
        "korean": "ko",
        "french": "fr",
        "german": "de",
        "spanish": "es",
    }
    
    def run(self, params: str) -> Dict[str, Any]:
        """
        Translate text
        
        Args:
            params: "text,target_language"
            
        Returns:
            Dict with translation result
        """
        # Parse parameters
        parts = params.rsplit(",", 1)  # Split from right to handle commas in text
        
        if len(parts) != 2:
            raise ValueError("格式錯誤，請使用: translate[文字,目標語言]")
        
        text = parts[0].strip()
        target_lang = self._normalize_lang(parts[1].strip())
        
        if not text:
            raise ValueError("翻譯文字不能為空")
        
        try:
            from deep_translator import GoogleTranslator
            
            translator = GoogleTranslator(source='auto', target=target_lang)
            translated = translator.translate(text)
            
            return {
                "original": text,
                "translated": translated,
                "target_language": target_lang,
                "source_language": "auto"
            }
            
        except ImportError:
            logger.warning("deep-translator not installed, using mock")
            return self._mock_translate(text, target_lang)
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            raise ValueError(f"翻譯失敗: {str(e)}")
    
    def _normalize_lang(self, lang: str) -> str:
        """Normalize language code"""
        lang_lower = lang.lower()
        return self.LANG_ALIASES.get(lang_lower, lang)
    
    def _mock_translate(self, text: str, target_lang: str) -> Dict[str, Any]:
        """Return mock translation"""
        return {
            "original": text,
            "translated": f"[翻譯至 {target_lang}] {text}",
            "target_language": target_lang,
            "note": "模擬資料 - 需安裝 deep-translator"
        }
