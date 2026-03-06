from typing import Tuple
from init_selenium.templates import Language

class LanguageManager:
    """Handles browser language settings using a JSON configuration file"""

    def __init__(self, lang: str):
        """
        Initialize a LanguageManager instance for a given language.

        Parameters:
            lang (str): Name of the language to set in the browser.

        Attributes:
            lang (Language): A Language instance containing the language name and language code.
        """
        self.__separator = ","
        self.lang: Language = self.__get_lang(lang)

    def __get_lang(self, lang: str) -> Language:
        return Language(**{"name": lang, 
                           "langcode": self.__get_language_code(lang=lang)
                           })

    def __get_language_code(self, lang: str) -> Tuple[str, str]:
        """
        Retrieves language code from JSON configuration
        Returns tuple of (language_code, language_code)
        """

        lang_label: str = LANGUAGES["langs"].get(lang, None)

        if lang_label is None:
            raise KeyError(f"Language '{self.lang}' not found in configuration")

        if self.__separator not in lang_label:
            # Extract primary language code
            primary_lang = lang_label.strip()
            return primary_lang+"-"+primary_lang.upper(), primary_lang
        else:
            try:
                # Extract primary and secondary language codes
                primary_lang, secondary_lang = lang_label.split(self.__separator)
                return primary_lang.strip(), secondary_lang.strip()
            except ValueError:
                raise ValueError(f"Invalid language label: {lang_label}")

LANGUAGES = {
    "langs": 
          {"Abkhazian": "ab",
           "Afar": "aa",
           "Afrikaans": "af",
           "Akan": "ak",
           "Albanian": "sq",
           "Amharic": "am",
           "Arabic": "ar",
           "Aragonese": "an",
           "Armenian": "hy",
           "Assamese": "as",
           "Avaric": "av",
           "Avestan": "ae",
           "Aymara": "ay",
           "Azerbaijani": "az",
           "Bambara": "bm",
           "Bashkir": "ba",
           "Basque": "eu",
           "Belarusian": "be",
           "Bengali": "(Bangla) bn",
           "Bihari": "bh",
           "Bislama": "bi",
           "Bosnian": "bs",
           "Breton": "br",
           "Bulgarian": "bg",
           "Burmese": "my",
           "Catalan": "ca",
           "Chamorro": "ch",
           "Chechen": "ce",
           "Chichewa,": "Chewa, Nyanja ny",
           "Chinese": "(Traditional) zh-Hant",
           "Chuvash": "cv",
           "Cornish": "kw",
           "Corsican": "co",
           "Cree": "cr",
           "Croatian": "hr",
           "Czech": "cs",
           "Danish": "da",
           "Divehi,": "Dhivehi, Maldivian dv",
           "Dutch": "nl",
           "Dzongkha": "dz",
           "English": "en",
           "English-Australia": "en-AU, en",
           "English-USA": "en-US, en",
           "Esperanto": "eo",
           "Estonian": "et",
           "Ewe": "ee",
           "Faroese": "fo",
           "Fijian": "fj",
           "Finnish": "fi",
           "French": "fr",
           "Fula,": "Fulah, Pulaar, Pular ff",
           "Gaelic": "(Manx) gv",
           "Galician": "gl",
           "Georgian": "ka",
           "German": "de",
           "Greek": "el",
           "Greenlandic": "kl",
           "Guarani": "gn",
           "Gujarati": "gu",
           "Haitian": "Creole ht",
           "Hausa": "ha",
           "Hebrew": "he",
           "Herero": "hz",
           "Hindi": "hi",
           "Hiri": "Motu ho",
           "Hungarian": "hu",
           "Icelandic": "is",
           "Ido": "io",
           "Igbo": "ig",
           "Indonesian": "id, in",
           "Interlingua": "ia",
           "Interlingue": "ie",
           "Inuktitut": "iu",
           "Inupiak": "ik",
           "Irish": "ga",
           "Italian": "it",
           "Japanese": "ja",
           "Javanese": "jv",
           "Kalaallisut,": "Greenlandic kl",
           "Kannada": "kn",
           "Kanuri": "kr",
           "Kashmiri": "ks",
           "Kazakh": "kk",
           "Khmer": "km",
           "Kikuyu": "ki",
           "Kinyarwanda": "(Rwanda) rw",
           "Kirundi": "rn",
           "Komi": "kv",
           "Kongo": "kg",
           "Korean": "ko",
           "Kurdish": "ku",
           "Kwanyama": "kj",
           "Kyrgyz": "ky",
           "Lao": "lo",
           "Latin": "la",
           "Latvian": "(Lettish) lv",
           "Limburgish": "( Limburger) li",
           "Lingala": "ln",
           "Lithuanian": "lt",
           "Luga-Katanga": "lu",
           "Luganda,": "Ganda lg",
           "Luxembourgish": "lb",
           "Macedonian": "mk",
           "Malagasy": "mg",
           "Malay": "ms",
           "Malayalam": "ml",
           "Maltese": "mt",
           "Manx": "gv",
           "Maori": "mi",
           "Marathi": "mr",
           "Marshallese": "mh",
           "Moldavian": "mo",
           "Mongolian": "mn",
           "Nauru": "na",
           "Navajo": "nv",
           "Ndonga": "ng",
           "Nepali": "ne",
           "Northern": "Ndebele nd",
           "Norwegian": "nynorsk nn",
           "Nuosu": "ii",
           "Occitan": "oc",
           "Ojibwe": "oj",
           "Old": "Church Slavonic, Old Bulgarian cu",
           "Oriya": "or",
           "Oromo": "(Afaan Oromo) om",
           "Ossetian": "os",
           "Pashto,": "Pushto ps",
           "Persian": "(Farsi) fa",
           "Polish": "pl",
           "Portuguese": "pt",
           "Punjabi": "(Eastern) pa",
           "Pāli": "pi",
           "Quechua": "qu",
           "Romanian": "ro",
           "Romansh": "rm",
           "Russian": "ru",
           "Sami": "se",
           "Samoan": "sm",
           "Sango": "sg",
           "Sanskrit": "sa",
           "Serbian": "sr",
           "Serbo-Croatian": "sh",
           "Sesotho": "st",
           "Setswana": "tn",
           "Shona": "sn",
           "Sichuan": "Yi ii",
           "Sindhi": "sd",
           "Sinhalese": "si",
           "Siswati": "ss",
           "Slovak": "sk",
           "Slovenian": "sl",
           "Somali": "so",
           "Southern": "Ndebele nr",
           "Spanish-Spain": "es-ES, es",
           "Sundanese": "su",
           "Swahili": "(Kiswahili) sw",
           "Swati": "ss",
           "Swedish": "sv",
           "Tagalog": "tl",
           "Tahitian": "ty",
           "Tajik": "tg",
           "Tamil": "ta",
           "Tatar": "tt",
           "Telugu": "te",
           "Thai": "th",
           "Tibetan": "bo",
           "Tigrinya": "ti",
           "Tonga": "to",
           "Tsonga": "ts",
           "Turkish": "tr",
           "Turkmen": "tk",
           "Twi": "tw",
           "Ukrainian": "uk",
           "Urdu": "ur",
           "Uyghur": "ug",
           "Uzbek": "uz",
           "Venda": "ve",
           "Vietnamese": "vi",
           "Volapük": "vo",
           "Wallon": "wa",
           "Welsh": "cy",
           "Western": "Frisian fy",
           "Wolof": "wo",
           "Xhosa": "xh",
           "Yiddish": "yi, ji",
           "Yoruba": "yo",
           "Zhuang,": "Chuang za",
           "Zulu": "zu"}
}