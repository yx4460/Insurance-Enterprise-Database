# Enterprise Data Architecture for an Insurance Company — Final Project

NYU CSCI-GA.2433 Database Systems, Fall 2026.

## Project organization
- `Part_I_ER_Model/`: conceptual insurance entity/relationship diagrams.
- `Part_II_Logical_Model/`: PostgreSQL logical model SQL, draw.io, dictionary.
- `Part_III_Physical_Cloud_ML/`: 30-table physical schema SQL, six index definitions, validation queries, original ML training script and quote workflow. Cloud environment is evidenced in prior report rather than automated here.
- `Part_IV_Application/`: functional Streamlit + SQLAlchemy + scikit-learn data-driven county analytics application; see its README for setup.
- `evidence/`: locally captured Streamlit and PostgreSQL screenshots of original run and change-triggered retraining.
- `report/`: Part IV final report in editable Microsoft Word format.

## Requirements and security
Python 3, PostgreSQL 17, packages in Part_IV_Application/requirements.txt. Set DATABASE_URL in your environment; **never commit credentials**. The repository includes a public CDC PLACES 2025 county CSV.

## Important scope
The application stores county-level analyses in two application tables inside insurance_part3, alongside (but not writing into) the 30-table insurance base schema. It is not a quote/underwriting engine, does not ingest unstructured documents, and does not continuously poll without external scheduling. A GitHub URL must be added to the report by the submitting team after publishing this repository.
