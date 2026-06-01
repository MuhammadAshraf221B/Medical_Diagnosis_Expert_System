from rdflib import Graph, Namespace

# LOAD ONTOLOGY

g = Graph()
g.parse("medical_ontology_new.ttl", format="turtle")

EX = Namespace("http://www.example.org/mdes#")
g.bind("ex", EX)

print("Ontology Loaded Successfully!")
print("Number of triples:", len(g))


# HELPER FUNCTIONS

def clean(uri):
    return str(uri).split("#")[-1]


def run_query(query, title="Results"):

    results = list(g.query(query))

    print(f"\n===== {title} =====")

    if not results:
        print("No results found")
        return

    for i, row in enumerate(results, 1):
        print(f"{i}. {clean(row[0])}")


def run_query_multi(query, title="Results"):

    results = list(g.query(query))

    print(f"\n===== {title} =====")

    if not results:
        print("No results found")
        return

    for row in results:
        print(" | ".join(clean(r) for r in row))


# PREFIX

PREFIX = """
PREFIX : <http://www.example.org/mdes#>
"""


# QUERIES

# All Patients (improved using VALUES)
QUERY_PATIENTS = PREFIX + """
SELECT ?p
WHERE {
    ?p a ?type .
    VALUES ?type { :AdultPatient :ElderlyPatient }
}
"""


# Elderly Patients
QUERY_ELDERLY = PREFIX + """
SELECT ?p
WHERE {
    ?p a :ElderlyPatient .
}
"""


# Cough Patients
QUERY_COUGH = PREFIX + """
SELECT ?p
WHERE {
    ?p :hasSymptom :Symptom_Cough .
}
"""


# Fever Patients
QUERY_FEVER = PREFIX + """
SELECT ?p
WHERE {
    ?p :hasSymptom :Symptom_Fever .
}
"""


# Fever + Dyspnea
QUERY_FEVER_DYSPNEA = PREFIX + """
SELECT ?p
WHERE {
    ?p :hasSymptom :Symptom_Fever .
    ?p :hasSymptom :Symptom_Dyspnea .
}
"""


# Pneumonia Cases
QUERY_PNEUMONIA = PREFIX + """
SELECT ?p
WHERE {
    ?p :hasDiagnosis :Dx_CAP .
}
"""


# Diabetes Cases
QUERY_DIABETES = PREFIX + """
SELECT ?p
WHERE {
    ?p :hasDiagnosis :Dx_DM2 .
}
"""


# Meningitis Cases
QUERY_MENINGITIS = PREFIX + """
SELECT ?p
WHERE {
    ?p :hasDiagnosis :Dx_Meningitis .
}
"""


# Treatments
QUERY_TREATMENTS = PREFIX + """
SELECT ?dx ?t
WHERE {
    ?dx :suggestsTreatment ?t .
}
"""


# Escalation Cases
QUERY_ESCALATION = PREFIX + """
SELECT ?dx ?a
WHERE {
    ?dx :triggersEscalation ?a .
}
"""


# INFERENCE RULES

# Pneumonia-like candidates (improved)
def infer_pneumonia_candidates():

    query = PREFIX + """
    SELECT ?p
    WHERE {
        ?p :hasSymptom :Symptom_Fever .
        ?p :hasSymptom :Symptom_Cough .
        ?p :hasSymptom :Symptom_Dyspnea .
    }
    """

    run_query(query, "Pneumonia-like Candidates")


# Neurological emergency (FIXED & STRONGER)
def infer_neurological_emergency():

    query = PREFIX + """
    SELECT ?p
    WHERE {
        ?p :hasSymptom :Symptom_SevereHeadache .
        ?p :hasSymptom :Symptom_NeckStiffness .
        ?p :hasSymptom :Symptom_Fever .
    }
    """

    run_query(query, "Neurological Emergency Candidates")


# High risk elderly
def infer_high_risk_elderly():

    query = PREFIX + """
    SELECT ?p
    WHERE {
        ?p a :ElderlyPatient .
        ?p :hasSymptom :Symptom_Fever .
    }
    """

    run_query(query, "High Risk Elderly Patients")


# PATIENT DIAGNOSIS LOOKUP

def get_patient_diagnosis(patient_id):

    query = PREFIX + f"""
    SELECT ?dx
    WHERE {{
        :{patient_id} :hasDiagnosis ?dx .
    }}
    """

    results = list(g.query(query))

    print(f"\n===== Diagnosis for {patient_id} =====")

    if not results:
        print("No diagnosis found")
        return

    for row in results:
        print(clean(row[0]))


# CHATBOT

def chatbot():

    print("\n=== Medical Chatbot Started ===")

    print("""Commands:patients/ elderly/ cough/ fever/ pneumonia/ diabetes/ meningitis/ neuro/ risk/ diagnosis Patient_0xx/ exit""")

    while True:

        raw = input("Ask: ").strip()
        q = raw.lower()

        if q == "exit":
            break

        elif q == "patients":
            run_query(QUERY_PATIENTS, "All Patients")

        elif q == "elderly":
            run_query(QUERY_ELDERLY, "Elderly Patients")

        elif q == "cough":
            run_query(QUERY_COUGH, "Cough Patients")

        elif q == "fever":
            run_query(QUERY_FEVER, "Fever Patients")

        elif q == "pneumonia":
            run_query(QUERY_PNEUMONIA, "Pneumonia Cases")

        elif q == "diabetes":
            run_query(QUERY_DIABETES, "Diabetes Cases")

        elif q == "meningitis":
            run_query(QUERY_MENINGITIS, "Meningitis Cases")

        elif q == "neuro":
            infer_neurological_emergency()

        elif q == "risk":
            infer_high_risk_elderly()

        elif q.startswith("diagnosis"):

            parts = raw.split()

            if len(parts) == 2:
                get_patient_diagnosis(parts[1])

            else:
                print("Usage: diagnosis Patient_001")

        else:
            print("Unknown command")


# Main

if __name__ == "__main__":

    run_query(QUERY_PATIENTS, "All Patients")

    run_query(QUERY_COUGH, "Cough Patients")

    run_query(QUERY_FEVER_DYSPNEA, "Fever + Dyspnea Cases")

    run_query(QUERY_PNEUMONIA, "Pneumonia Cases")

    run_query_multi(QUERY_TREATMENTS, "Treatments (DX -> Treatment)")

    run_query(QUERY_ESCALATION, "Escalation Cases")

    infer_pneumonia_candidates()

    infer_neurological_emergency()

    infer_high_risk_elderly()

    chatbot()