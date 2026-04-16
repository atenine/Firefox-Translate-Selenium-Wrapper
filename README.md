# Firefox Translate Selenium Wrapper

This wrapper was created (is currently being worked on) to assist in LING 220. Stuff is still in progress c:

# Usage
The point of this is to have an automated method of querying the Firefox Translate features. Pass in a csv with source, target, and text to be translated. Get a log that contains the output text.

Other things I'd like to do:
- capture in the output whether or not the language detection worked properly
- take in a csv and have a csv log, to make this easier to pass to something like sacrebleu (this has the added benefit of also not having to open and close the firefox driver every single time we want to translate a new string)