from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select


def main():
    # incredibly silly hacky solution to benchmark firefox translate

    # kinda annoying, but these NEED to be set because the default is to toggle these off
    options = Options()
    # options.set_preference("browser.ai.control.translations", "available")
    options.set_preference("browser.translations.enable", True)
    options.set_preference("browser.translations.useHTML", True)

    driver = webdriver.Firefox(options=options)
    driver.get("about:translations")

    def get_shadow_root(element):
        shadow_root = driver.execute_script('return arguments[0].shadowRoot', element)
        return shadow_root

    global source_dropdown, target_dropdown, source_textarea, target_textarea
    # there's these moz-wrappers around input, so we first find the wrappers and then expand a "shadow root"
    # and THEN we can get the actual dropdowns
    source_dropdown_moz_wrapper = get_shadow_root(driver.find_element(By.ID, "about-translations-source-select"))
    target_dropdown_moz_wrapper = get_shadow_root(driver.find_element(By.ID, "about-translations-target-select"))

    source_dropdown = Select(source_dropdown_moz_wrapper.find_element(By.ID, 'input'))
    target_dropdown = Select(target_dropdown_moz_wrapper.find_element(By.ID, 'input'))

    source_textarea = driver.find_element(By.ID, "about-translations-source-textarea")
    target_textarea = driver.find_element(By.ID, "about-translations-target-textarea")    

    return

def translate(input_text, source_lang_cd, target_lang_cd):
    # check if the attempted source_lang_cd is even in the list of supported options
    if source_lang_cd not in source_dropdown.options:
        print("Source language " + source_lang_cd + " is not in the list of options.")
        return
    if target_lang_cd not in source_dropdown.options:
        print("Target language " + target_lang_cd + " is not in the list of options.")
        return

    # first, we check to see if the proper language is detected
    source_textarea.send_keys(input_text)
    detected_language = source_dropdown.all_selected_options[0] # i assume we grab the 0th one, but maybe it'll give us just the item
    print("Detected language: " + repr(detected_language))

    # if the detected language isn't correct, select the correct source language
    if detected_language != source_lang_cd:
        source_dropdown.select_by_value(source_lang_cd)
        print("Manually selected language: " + source_lang_cd)

    target_dropdown.select_by_value(target_lang_cd)

    source_textarea.send_keys(input_text)

    # TODO: put some code here to detect + wait for the translation to finish
    print(repr(target_textarea))

    return repr(target_textarea)


if __name__ == "__main__":
    main()