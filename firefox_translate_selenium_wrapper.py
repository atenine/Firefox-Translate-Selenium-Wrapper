from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import sys
import pandas as pd


def get_shadow_root(element):
        shadow_root = driver.execute_script('return arguments[0].shadowRoot', element)
        return shadow_root


def refreshLocators():
    # this is a pain, but reloading the page makes it necessary
    # there's these moz-wrappers around input, so we first find the wrappers and then expand a "shadow root"
    # and THEN we can get the actual dropdowns
    source_dropdown_moz_wrapper = get_shadow_root(driver.find_element(By.ID, "about-translations-source-select"))
    target_dropdown_moz_wrapper = get_shadow_root(driver.find_element(By.ID, "about-translations-target-select"))

    global source_dropdown, target_dropdown, source_textarea, target_textarea 
    source_dropdown = Select(source_dropdown_moz_wrapper.find_element(By.ID, 'input'))
    target_dropdown = Select(target_dropdown_moz_wrapper.find_element(By.ID, 'input'))

    source_textarea = driver.find_element(By.ID, "about-translations-source-textarea")
    target_textarea = driver.find_element(By.ID, "about-translations-target-textarea")


def main():
    # incredibly silly hacky solution to benchmark firefox translate

    if len(sys.argv) <= 1:
        print("Missing required argument; path to an input CSV is required.")
        return
    
    print("Reading .csv......")
    df = pd.read_csv(sys.argv[1])

    # kinda annoying, but these NEED to be set because the default is to toggle these off
    options = Options()
    # options.set_preference("browser.ai.control.translations", "available")
    options.set_preference("browser.translations.enable", True)
    options.set_preference("browser.translations.useHTML", True)

    global driver
    driver = webdriver.Firefox(options=options)
    driver.get("about:translations")

    global source_dropdown, target_dropdown, source_textarea, target_textarea
    refreshLocators()
    
    # wait for a lil bit, it seems that the language list needs a second to load
    wait = WebDriverWait(driver, timeout=2)
    # really silly function here
    wait.until(lambda _ : "en" in [element.get_attribute("value") for element in source_dropdown.options])

    out_list = []

    # main loop!
    for i, row in df.iterrows():
        detected, translation = translate(row['source'], row['target'], row['text']) 
        if detected is not None:
            # add to df if translation didn't fail
            out_list.append({'detected': detected, 'translation': translation})
            
    out_df = pd.DataFrame(out_list)

    driver.close()
    out_df.to_csv("./logs/" + sys.argv[1].split("\\")[-1]) # I can just tell this slash is gonna cause problems

    return

def translate(source_lang_cd:str, target_lang_cd:str, input_text):
    # check if the attempted source_lang_cd is even in the list of supported options
    # print(source_dropdown.options)
    language_list = [element.get_attribute("value") for element in source_dropdown.options]
    # print(language_list)

    if source_lang_cd not in language_list:
        print("Source language " + source_lang_cd + " is not in the list of options.")
        return [None, None]
    if target_lang_cd not in language_list:
        print("Target language " + target_lang_cd + " is not in the list of options.")
        return [None, None]

    # select our fields
    target_dropdown.select_by_value(target_lang_cd)
    source_textarea.send_keys(input_text)

    # wait for the translation to finish
    wait = WebDriverWait(driver, timeout=20)
    # yes, all three of these conditions are necessary :(
    wait.until(lambda _ : target_textarea.get_attribute("value") != "Translating…" and
               target_textarea.get_attribute("value") is not None and
               target_textarea.get_attribute("value") != "")
    print(target_textarea.get_attribute("value"))

    # check to see if the proper language is detected
    detected_language = source_dropdown.all_selected_options[0].text # i assume we grab the 0th one, but maybe it'll give us just the item
    print("Detected language: " + repr(detected_language))

    # if the detected language isn't correct, select the correct source language and redo translation
    detected = True
    if detected_language != source_lang_cd:
        detected = False
        source_dropdown.select_by_value(source_lang_cd)
        print("Manually selected language: " + source_lang_cd)

        # wait for the translation to finish
        wait = WebDriverWait(driver, timeout=10)
        wait.until(lambda _ : target_textarea.get_attribute("value") != "Translating...")
        translation = target_textarea.get_attribute("value")

    else:
        translation = target_textarea.get_attribute("value")
    
    # this is the most straightforwards way I could think of to reset both the source and target
    # (the target doesn't clear when the source does, soooo)
    driver.get("about:translations")
    refreshLocators()

    return detected, translation


if __name__ == "__main__":
    main()