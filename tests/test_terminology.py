import pytest
from backend.terminology.loinc_mapper import LOINCMapper
from backend.terminology.snomed_mapper import SNOMEDMapper
from backend.terminology.icd_mapper import ICD10Mapper


def test_loinc_mapping():
    # Exact synonym
    code, name, conf = LOINCMapper.map_term("Hb")
    assert code == "718-7"
    assert name == "Hemoglobin"
    assert conf == 1.0

    # Glucose
    code_glu, name_glu, _ = LOINCMapper.map_term("Fasting Blood Sugar")
    assert code_glu == "1558-6"

    # White blood cells
    code_wbc, name_wbc, _ = LOINCMapper.map_term("WBC")
    assert code_wbc == "6690-2"


def test_snomed_mapping():
    code, name, conf = SNOMEDMapper.map_term("Type 2 Diabetes")
    assert code == "44054006"
    assert name == "Type 2 Diabetes Mellitus"


def test_icd10_mapping():
    code, name, conf = ICD10Mapper.map_term("Essential Hypertension")
    assert code == "I10"
