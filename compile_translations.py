import polib


# Compile Turkish translation file.
tr_po = polib.pofile("locales/tr/LC_MESSAGES/messages.po")
tr_po.save_as_mofile("locales/tr/LC_MESSAGES/messages.mo")

# Compile German translation file.
de_po = polib.pofile("locales/de/LC_MESSAGES/messages.po")
de_po.save_as_mofile("locales/de/LC_MESSAGES/messages.mo")

print("Translation files compiled successfully.")