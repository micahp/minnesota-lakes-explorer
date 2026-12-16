import importlib.util
import unittest
from pathlib import Path
p=Path(__file__).with_name("build-lake-catalog.py")
spec=importlib.util.spec_from_file_location("catalog",p)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class TestCatalog(unittest.TestCase):
    def test_canonical_and_exact_id_match(self):
        self.assertEqual(m.canonical_id('="1234500"'),"01234500")
        self.assertIsNone(m.canonical_id('="S-123-4"'))
        metadata=[{"DOW":"1234500","LAKE_NAME":"Pine","COUNTY_NAME":"A"},{"DOW":"2234500","LAKE_NAME":"Pine","COUNTY_NAME":"B"}]
        rows=[{"ID":'="01234500"',"WATER_BODY_NAME":"Pine","SPECIES_CODE":"walleye","TOTAL_CATCH":"5","SURVEY_DATE":"2023-10-10"},
              {"ID":'="02234500"',"WATER_BODY_NAME":"Pine","SPECIES_CODE":"bluegill","TOTAL_CATCH":"2","SURVEY_DATE":"2024-01-10"},
              {"ID":'="01234500"',"SPECIES_CODE":"pike","TOTAL_CATCH":"0","SURVEY_DATE":"2023-10-10"},
              {"ID":"unknown","WATER_BODY_NAME":"Pine","SPECIES_CODE":"pike","TOTAL_CATCH":"10","SURVEY_DATE":"2023-10-10"}]
        lakes,_,stats=m.build(metadata,rows)
        self.assertEqual(lakes[0]["species"],["Walleye"])
        self.assertEqual(lakes[1]["species"],["Bluegill"])
        self.assertEqual(stats["acceptedPositiveSurveyRows"],2)
    def test_conflicting_id_metadata_fails_closed(self):
        metadata=[{"DOW":"1234500","LAKE_NAME":"Pine","COUNTY_NAME":"A"},{"DOW":"01234500","LAKE_NAME":"Pine","COUNTY_NAME":"B"}]
        lakes,_,stats=m.build(metadata,[{"ID":"01234500","SPECIES_CODE":"pike","TOTAL_CATCH":"3","SURVEY_DATE":"2023-01-01"}])
        self.assertEqual(lakes,[])
        self.assertEqual(stats["rejections"]["conflicting_metadata_ids"],1)
if __name__=="__main__":unittest.main()
