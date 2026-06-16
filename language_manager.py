import gettext # multilingual support module
import locale # locale settings (tarih / para)
import json # settings.json dosyasini okumak ve yazmak
import os # check if the file exists or not

# uses message.mo file
# seçili dili saklar, settings.json'dan son seçilen dili okur, gettext ile ilgili dili yükler, değişimde yeni dili kaydeder, metinleri çevirir


# Global variable for the translation function.
_ = gettext.gettext


# Class responsible for language management.
class LanguageManager:

    CONFIG_FILE = "settings.json" # sec1ilen dilin kaydedildiği dosya

    def __init__(self): #constructor

        # Display names and language codes for Combobox.
        self.lang_options = {"English": "en" , "Türkçe": "tr" , "Deutsch": "de"}

        # Load saved language from settings.json. -- program açılırken önceden kaydedilmis dili okur
        self.current_lang = self.load_config()

        # Activate selected language.
        self.load_language(self.current_lang)

    def load_config(self):

        # Load selected language from settings.json.
        # dosya varsa açar yoksa "en" döner

        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, "r", encoding="utf-8") as f: # read formatinda açar, türkçe karakterleri bozmamak için utf-8
                    config = json.load(f) # json to python dictionay
                    return config.get("language", "en")

            except (json.JSONDecodeError, IOError): # json bozuksa program çökmeden "en" döner
                return "en"

        return "en"

    def save_config(self, lang_code):

        # Save selected language to settings.json.
        # dosya yoksa oluşturur, varsa üstüne yazar

        try:
            with open(self.CONFIG_FILE, "w", encoding="utf-8") as f: # yazma modunda açar
                json.dump({"language": lang_code}, f, ensure_ascii = False, indent=4) # json formatinda dosyaya kaydeder

        except IOError as e: # dosyaya yazarken hata olursa terminale yazar ama program çökmez
            print(f"Unable to save configuration: {e}")

    def load_language(self, lang_code):

        # Load selected language translations.
        # seçilen dili gettext ile yükler

        global _

        # locales klasörüne bakar, lang_code bul, LC_MESSAGES içindeki .mo oku

        try:
            translator = gettext.translation(domain="messages", # search messages.mo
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
        # kullanıcı dil değiştirince çağırılır

        self.current_lang = lang_code # change active language
        self.load_language(self.current_lang) # load new language's .mo file
        self.save_config(self.current_lang) # save new language into settings.json

    def get_text(self, text):

        # Return translated text to selected language.
        return _(text)


if __name__ == "__main__":

    lm = LanguageManager()

    print("Current Language:", lm.current_lang)
    print(lm.get_text("Login"))

    lm.change_language("tr")
    print("Changed Language:", lm.current_lang)
    print(lm.get_text("Login"))
