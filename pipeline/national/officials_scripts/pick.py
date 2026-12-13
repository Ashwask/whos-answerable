import re
DESG=re.compile(r'collector|district magistrate|deputy commissioner|\bD\.?M\.?\b|\bD\.?C\.?\b|district development commissioner|district commissioner|जिलाधिकारी|जिला ?धिकारी|कलेक्टर|कलक्टर|जिल्‍?हाधिकारी|जिल्हाधिकारी|उपायुक्त|उपयुक्त|उपायुक्‍त|जिला दण्डाधिकारी|जिला दंडाधिकारी|जिला मजिस्ट्रेट|जिलादंडाधिकारी|ಜಿಲ್ಲಾಧಿಕಾರಿ|ಉಪ ಆಯುಕ್ತ|மாவட்ட ஆட்சி|ஆட்சியர்|కలెక్టర్|കളക്ട|കലക്ട|জেলা শাসক|জেলাশাসক|জিলা|উপায়ুক্ত|ଜିଲ୍ଲାପାଳ|કલેક્ટર|ਡਿਪਟੀ ਕਮਿਸ਼ਨਰ|deputy commisioner|dy\.? commissioner',re.I)
NOTDC=re.compile(r'additional|addl|\badc\b|joint|assistant|sub[- ]?divisional|minister|superintendent|\bSP\b|chief executive|\bCEO\b|guardian|commissioner of police|divisional commissioner|deputy development|municipal|\bZP\b|zilla|zila parishad|अपर|अतिरिक्त|सहायक|मुख्य विकास|मंत्री|पुलिस|आयुक्त,|मुख्य कार्यकारी|ಮುಖ್ಯ ಕಾರ್ಯನಿರ್ವಾಹಕ|ಅಪರ|ಹೆಚ್ಚುವರಿ',re.I)
def isdesg(t): return bool(DESG.search(t)) and not NOTDC.search(t)
def pick(boxes):
  for a,b in boxes:
    if isdesg(b) and not isdesg(a) and not DESG.search(a): return a,b
    if isdesg(a) and not DESG.search(b): return b,a
  return None
