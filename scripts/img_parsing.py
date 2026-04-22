from docling.datamodel.base_models import InputFormat
from docling.document_extractor import DocumentExtractor

extractor = DocumentExtractor(allowed_formats=[InputFormat.IMAGE, InputFormat.PDF],)

file_path = (
    "C:/Users/Admin/Desktop/omar/claude-code/docling_test/test.jpg"
)


from pydantic import BaseModel
from typing import List

class PrayerDay(BaseModel):
    date: str
    fajr: str
    dhuhr: str
    asr: str
    maghrib: str
    isha: str

class PrayerMonth(BaseModel):
    days: List[PrayerDay]


result = extractor.extract(
    source=file_path,
    template=PrayerMonth,

)


print(result.pages)
