import streamlit as st
from rdflib import Graph, Namespace

g = Graph()
g.parse("medical_ontology_new.ttl", format="turtle")

EX = Namespace("http://www.example.org/mdes#")

st.set_page_config(page_title="Medical Expert System", layout="wide")

st.title("Medical Expert System (User Mode Only)")

st.success(f"Ontology Loaded Successfully | Triples: {len(g)}")

rules = [
    {
        "name": "Pneumonia_Classic",
        "if": ["Symptom_Fever", "Symptom_Cough", "Symptom_Dyspnea"],
        "then": "Pneumonia_Suspected"
    },
    {
        "name": "Pneumonia_Possible",
        "if": ["Symptom_Fever", "Symptom_Cough"],
        "then": "Pneumonia_Possible"
    },
    {
        "name": "Meningitis_Classic",
        "if": ["Symptom_Headache", "Symptom_NeckStiffness", "Symptom_Fever"],
        "then": "Meningitis_Suspected"
    },
    {
        "name": "Neuro_Emergency",
        "if": ["Symptom_SevereHeadache", "Symptom_NeckStiffness"],
        "then": "Neurological_Emergency"
    },
    {
        "name": "Cardiac_Risk",
        "if": ["Symptom_ChestPain", "Symptom_Palpitations"],
        "then": "Cardiac_Risk"
    },
    {
        "name": "Diabetes_Risk",
        "if": ["Symptom_Polyuria", "Symptom_Polydipsia"],
        "then": "Diabetes_Risk"
    },
    {
        "name": "GI_Disorder",
        "if": ["Symptom_Nausea", "Symptom_EpigastricPain"],
        "then": "Gastrointestinal_Disorder"
    },
    {
        "name": "Systemic_Infection",
        "if": ["Symptom_Fever", "Symptom_Dyspnea"],
        "then": "Systemic_Infection_Risk"
    }
]

st.subheader("Enter Patient Symptoms")

all_symptoms = sorted({
    "Symptom_Fever",
    "Symptom_Cough",
    "Symptom_Dyspnea",
    "Symptom_Headache",
    "Symptom_NeckStiffness",
    "Symptom_ChestPain",
    "Symptom_Palpitations",
    "Symptom_Polyuria",
    "Symptom_Polydipsia",
    "Symptom_BlurredVision",
    "Symptom_Nausea",
    "Symptom_EpigastricPain",
    "Symptom_SevereHeadache"
})

selected = st.multiselect("Select symptoms:", all_symptoms)

def forward_chaining(user_symptoms):
    inferred = []
    trace = []
    changed = True

    while changed:
        changed = False

        for rule in rules:
            if all(sym in user_symptoms for sym in rule["if"]):
                if rule["then"] not in inferred:
                    inferred.append(rule["then"])
                    trace.append(f"{rule['name']} fired -> {rule['then']}")
                    changed = True

    return inferred, trace

if st.button("Diagnose"):

    if not selected:
        st.warning("Please select at least one symptom")

    else:
        inferred, trace = forward_chaining(selected)

        st.subheader("Diagnosis Result")

        if inferred:
            for r in inferred:
                st.success(r)
        else:
            st.info("No condition detected")

        st.subheader("Reasoning Trace")

        if trace:
            for t in trace:
                st.write(t)
        else:
            st.info("No rules fired")