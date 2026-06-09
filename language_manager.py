import gettext # multilingual support module
import locale # locale settings (tarih / para)
import json # settings.json dosyasini okumak ve yazmak
import os # check if the file exists or not

# uses message.mo file


# Global variable for the translation function.
_ = gettext.gettext


# Class responsible for language management.
class LanguageManager:

    CONFIG_FILE = "settings.json" # selected language

    def __init__(self): #constructor

        # Display names and language codes for Combobox.
        self.lang_options = {"English": "en" , "Türkçe": "tr" , "Deutsch": "de"}

        # Load saved language from settings.json.
        self.current_lang = self.load_config()

        # Activate selected language.
        self.load_language(self.current_lang)

    def load_config(self):

        # Load selected language from settings.json.
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, "r", encoding="utf-8") as f:
                    config = json.load(f) # json to python dictionay
                    return config.get("language", "en")

            except (json.JSONDecodeError, IOError):
                return "en"

        return "en"

    def save_config(self, lang_code):

        # Save selected language to settings.json.
        try:
            with open(self.CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(
                    {"language": lang_code},
                    f,
                    ensure_ascii=False,
                    indent=4
                )

        except IOError as e:
            print(f"Unable to save configuration: {e}")

    def load_language(self, lang_code):

        # Load selected language translations.
        global _

        try:
            translator = gettext.translation(
                domain="messages", # search messages.mo
                localedir="locales", # locales folder -- main folder of translation
                languages=[lang_code] # which language to upload
            )
            _ = translator.gettext # update the function

        except FileNotFoundError:

            # Use default text if translation files are missing.
            _ = gettext.gettext

        # Update regional settings for date and time formatting.
        try:
            if lang_code == "tr":
                locale.setlocale(locale.LC_ALL, "tr_TR.UTF-8")

            elif lang_code == "de":
                locale.setlocale(locale.LC_ALL, "de_DE.UTF-8")

            else:
                locale.setlocale(locale.LC_ALL, "en_US.UTF-8")

        except locale.Error:

            # Fallback to system default if selected locale is not available.
            locale.setlocale(locale.LC_ALL, "")

    def change_language(self, lang_code):

        # Change current language and save it to settings.json.
        self.current_lang = lang_code # change active language
        self.load_language(self.current_lang) # load new language
        self.save_config(self.current_lang) # save new language

    def get_text(self, text):

        # Return translated text.
        return _(text)


if __name__ == "__main__":

    lm = LanguageManager()

    print("Current Language:", lm.current_lang)
    print(lm.get_text("Login"))

    lm.change_language("tr")
    print("Changed Language:", lm.current_lang)
    print(lm.get_text("Login"))