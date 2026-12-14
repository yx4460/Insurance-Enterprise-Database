-- CSCI-GA.2433 Project Part II | Proposed PostgreSQL logical schema
-- Core 26 tables follow the submitted Part I attributes. Four optional integration tables follow Part II report.
-- Field types, lengths, nullable choices and CHECK constraints are proposed design decisions, not verified production definitions.
-- No physical PostgreSQL deployment is claimed.

-- Account and Customer Management
CREATE TABLE "Account" (
    "AccountID" BIGINT PRIMARY KEY,
    "CompanyCode" VARCHAR(255) NOT NULL,
    "AccountName" VARCHAR(255) NOT NULL,
    "Address" TEXT NOT NULL,
    "AccountStatus" VARCHAR(255) NOT NULL
);

CREATE TABLE "BillingAccount" (
    "BillingAccountID" BIGINT PRIMARY KEY,
    "BillingAddress" TEXT NOT NULL,
    "InvoiceCategory" VARCHAR(255) NOT NULL,
    "EmployeeClass" VARCHAR(255) NOT NULL
);

CREATE TABLE "AccountBilling" (
    "AccountBillingID" BIGINT PRIMARY KEY,
    "AccountID" BIGINT NOT NULL,
    "BillingAccountID" BIGINT NOT NULL,
    "StartDate" DATE NOT NULL,
    "EndDate" DATE
);

CREATE TABLE "AccountLink" (
    "AccountLinkID" BIGINT PRIMARY KEY,
    "FromAccountID" BIGINT NOT NULL,
    "ToAccountID" BIGINT NOT NULL,
    "LinkType" VARCHAR(255) NOT NULL,
    "StartDate" DATE NOT NULL,
    "EndDate" DATE
);

CREATE TABLE "AccountAdmin" (
    "AdminID" BIGINT PRIMARY KEY,
    "AdminName" VARCHAR(255) NOT NULL,
    "Email" VARCHAR(255) NOT NULL,
    "Specialty" VARCHAR(255) NOT NULL
);

CREATE TABLE "AccountAdminAssignment" (
    "AssignmentID" BIGINT PRIMARY KEY,
    "AccountID" BIGINT NOT NULL,
    "AdminID" BIGINT NOT NULL,
    "SpecialtyRole" VARCHAR(255) NOT NULL,
    "StartDate" DATE NOT NULL,
    "EndDate" DATE
);

CREATE TABLE "AccountAlias" (
    "AliasID" BIGINT PRIMARY KEY,
    "AccountID" BIGINT NOT NULL,
    "LegacySystem" VARCHAR(255) NOT NULL,
    "SourceRecordKey" VARCHAR(255) NOT NULL,
    "OriginalAccountName" VARCHAR(255) NOT NULL
);

CREATE TABLE "Customer" (
    "CustomerID" BIGINT PRIMARY KEY,
    "CustomerName" VARCHAR(255) NOT NULL,
    "DateOfBirth" DATE,
    "Email" VARCHAR(255) NOT NULL,
    "CustomerType" VARCHAR(255) NOT NULL
);

CREATE TABLE "AccountMember" (
    "MembershipID" BIGINT PRIMARY KEY,
    "CustomerID" BIGINT NOT NULL,
    "AccountID" BIGINT NOT NULL,
    "StartDate" DATE NOT NULL,
    "EndDate" DATE
);

CREATE TABLE "CustomerRelation" (
    "CustomerRelationID" BIGINT PRIMARY KEY,
    "FromCustomerID" BIGINT NOT NULL,
    "ToCustomerID" BIGINT NOT NULL,
    "RelationType" VARCHAR(255) NOT NULL,
    "StartDate" DATE NOT NULL,
    "EndDate" DATE
);


-- Associates and Sales Operations
CREATE TABLE "Associate" (
    "AssociateID" BIGINT PRIMARY KEY,
    "AssociateName" VARCHAR(255) NOT NULL,
    "ContactInformation" TEXT NOT NULL,
    "AssociateStatus" VARCHAR(255) NOT NULL
);

CREATE TABLE "WritingNumber" (
    "WritingNumberID" BIGINT PRIMARY KEY,
    "AssociateID" BIGINT NOT NULL,
    "LicenseNumber" VARCHAR(255) NOT NULL,
    "State" VARCHAR(255) NOT NULL
);

CREATE TABLE "ManagerContract" (
    "ManagerContractID" BIGINT PRIMARY KEY,
    "WritingNumberID" BIGINT NOT NULL,
    "SitCode" VARCHAR(255) NOT NULL,
    "ParentManagerContractID" BIGINT,
    "TerritoryID" BIGINT NOT NULL
);

CREATE TABLE "AssociateAccountRole" (
    "AssociateAccountRoleID" BIGINT PRIMARY KEY,
    "ManagerContractID" BIGINT NOT NULL,
    "AccountID" BIGINT NOT NULL,
    "RoleType" VARCHAR(255) NOT NULL,
    "StartDate" DATE NOT NULL,
    "EndDate" DATE
);

CREATE TABLE "AssociateRelation" (
    "AssociateRelationID" BIGINT PRIMARY KEY,
    "FromAssociateID" BIGINT NOT NULL,
    "ToAssociateID" BIGINT NOT NULL,
    "RelationshipType" VARCHAR(255) NOT NULL
);

CREATE TABLE "Territory" (
    "TerritoryID" BIGINT PRIMARY KEY,
    "TerritoryName" VARCHAR(255) NOT NULL,
    "State" VARCHAR(255) NOT NULL,
    "Region" VARCHAR(255) NOT NULL,
    "District" VARCHAR(255) NOT NULL
);


-- Insurance Contracts and Benefits
CREATE TABLE "ProductPlan" (
    "ProductPlanID" BIGINT PRIMARY KEY,
    "LineOfBusiness" VARCHAR(255) NOT NULL,
    "ProductSeries" VARCHAR(255) NOT NULL,
    "PlanName" VARCHAR(255) NOT NULL
);

CREATE TABLE "Contract" (
    "ContractID" BIGINT PRIMARY KEY,
    "ProductPlanID" BIGINT NOT NULL,
    "AccountID" BIGINT,
    "EffectiveDate" DATE NOT NULL,
    "ContractStatus" VARCHAR(255) NOT NULL
);

CREATE TABLE "ContractParty" (
    "ContractPartyID" BIGINT PRIMARY KEY,
    "ContractID" BIGINT NOT NULL,
    "CustomerID" BIGINT NOT NULL,
    "PartyRole" VARCHAR(255) NOT NULL,
    "StartDate" DATE NOT NULL,
    "EndDate" DATE
);

CREATE TABLE "ContractBenefit" (
    "BenefitID" BIGINT PRIMARY KEY,
    "ContractID" BIGINT NOT NULL,
    "BenefitType" VARCHAR(255) NOT NULL,
    "RiderType" VARCHAR(255) NOT NULL,
    "EffectiveDate" DATE NOT NULL
);

CREATE TABLE "BenefitParty" (
    "BenefitPartyID" BIGINT PRIMARY KEY,
    "BenefitID" BIGINT NOT NULL,
    "CustomerID" BIGINT NOT NULL,
    "BeneficiaryRole" VARCHAR(255) NOT NULL
);

CREATE TABLE "ContractPremium" (
    "PremiumID" BIGINT PRIMARY KEY,
    "BenefitID" BIGINT NOT NULL,
    "SalesHistoryID" BIGINT NOT NULL,
    "PremiumAmount" NUMERIC(14,2) NOT NULL,
    "BillingFrequency" VARCHAR(255) NOT NULL,
    "EffectiveDate" DATE NOT NULL
);

CREATE TABLE "ContractSalesHistory" (
    "SalesHistoryID" BIGINT PRIMARY KEY,
    "ContractID" BIGINT NOT NULL,
    "ManagerContractID" BIGINT NOT NULL,
    "SoldAt" TIMESTAMP NOT NULL,
    "ActionType" VARCHAR(255) NOT NULL
);

CREATE TABLE "CommissionAllocation" (
    "CommissionID" BIGINT PRIMARY KEY,
    "PremiumID" BIGINT NOT NULL,
    "RecipientAssociateID" BIGINT NOT NULL,
    "CommissionAmount" NUMERIC(14,2) NOT NULL
);

CREATE TABLE "ProductionCredit" (
    "CreditID" BIGINT PRIMARY KEY,
    "PremiumID" BIGINT NOT NULL,
    "TerritoryID" BIGINT NOT NULL,
    "CreditAmount" NUMERIC(14,2) NOT NULL
);

CREATE TABLE "AssociateBeneficiary" (
    "DesignationID" BIGINT PRIMARY KEY,
    "AssociateID" BIGINT NOT NULL,
    "CustomerID" BIGINT NOT NULL,
    "Share" NUMERIC(9,4) NOT NULL
);


-- Part II CDC PLACES Integration
CREATE TABLE "ExternalDataset" (
    "DatasetID" BIGINT PRIMARY KEY,
    "DatasetName" VARCHAR(255) NOT NULL,
    "SourceURL" TEXT NOT NULL,
    "ReleaseYear" INTEGER NOT NULL,
    "StoragePath" TEXT NOT NULL
);

CREATE TABLE "GeographicArea" (
    "GeographicAreaID" BIGINT PRIMARY KEY,
    "CountyFIPS" CHAR(5) NOT NULL,
    "CountyName" VARCHAR(255) NOT NULL,
    "StateAbbr" CHAR(2) NOT NULL
);

CREATE TABLE "HealthIndicator" (
    "IndicatorID" BIGINT PRIMARY KEY,
    "IndicatorName" VARCHAR(255) NOT NULL,
    "Category" VARCHAR(255) NOT NULL,
    "Unit" VARCHAR(255) NOT NULL
);

CREATE TABLE "AreaHealthObservation" (
    "ObservationID" BIGINT PRIMARY KEY,
    "GeographicAreaID" BIGINT NOT NULL,
    "IndicatorID" BIGINT NOT NULL,
    "DatasetID" BIGINT NOT NULL,
    "Year" INTEGER NOT NULL,
    "Estimate" NUMERIC(9,4),
    "LowerCI" NUMERIC(9,4),
    "UpperCI" NUMERIC(9,4),
    "ValueType" VARCHAR(255) NOT NULL
);


ALTER TABLE "AccountBilling" ADD CONSTRAINT "fk_AccountBilling_AccountID" FOREIGN KEY ("AccountID") REFERENCES "Account" ("AccountID");
ALTER TABLE "AccountBilling" ADD CONSTRAINT "fk_AccountBilling_BillingAccountID" FOREIGN KEY ("BillingAccountID") REFERENCES "BillingAccount" ("BillingAccountID");
ALTER TABLE "AccountLink" ADD CONSTRAINT "fk_AccountLink_FromAccountID" FOREIGN KEY ("FromAccountID") REFERENCES "Account" ("AccountID");
ALTER TABLE "AccountLink" ADD CONSTRAINT "fk_AccountLink_ToAccountID" FOREIGN KEY ("ToAccountID") REFERENCES "Account" ("AccountID");
ALTER TABLE "AccountAdminAssignment" ADD CONSTRAINT "fk_AccountAdminAssignment_AccountID" FOREIGN KEY ("AccountID") REFERENCES "Account" ("AccountID");
ALTER TABLE "AccountAdminAssignment" ADD CONSTRAINT "fk_AccountAdminAssignment_AdminID" FOREIGN KEY ("AdminID") REFERENCES "AccountAdmin" ("AdminID");
ALTER TABLE "AccountAlias" ADD CONSTRAINT "fk_AccountAlias_AccountID" FOREIGN KEY ("AccountID") REFERENCES "Account" ("AccountID");
ALTER TABLE "AccountMember" ADD CONSTRAINT "fk_AccountMember_CustomerID" FOREIGN KEY ("CustomerID") REFERENCES "Customer" ("CustomerID");
ALTER TABLE "AccountMember" ADD CONSTRAINT "fk_AccountMember_AccountID" FOREIGN KEY ("AccountID") REFERENCES "Account" ("AccountID");
ALTER TABLE "CustomerRelation" ADD CONSTRAINT "fk_CustomerRelation_FromCustomerID" FOREIGN KEY ("FromCustomerID") REFERENCES "Customer" ("CustomerID");
ALTER TABLE "CustomerRelation" ADD CONSTRAINT "fk_CustomerRelation_ToCustomerID" FOREIGN KEY ("ToCustomerID") REFERENCES "Customer" ("CustomerID");
ALTER TABLE "WritingNumber" ADD CONSTRAINT "fk_WritingNumber_AssociateID" FOREIGN KEY ("AssociateID") REFERENCES "Associate" ("AssociateID");
ALTER TABLE "ManagerContract" ADD CONSTRAINT "fk_ManagerContract_WritingNumberID" FOREIGN KEY ("WritingNumberID") REFERENCES "WritingNumber" ("WritingNumberID");
ALTER TABLE "ManagerContract" ADD CONSTRAINT "fk_ManagerContract_ParentManagerContractID" FOREIGN KEY ("ParentManagerContractID") REFERENCES "ManagerContract" ("ManagerContractID");
ALTER TABLE "ManagerContract" ADD CONSTRAINT "fk_ManagerContract_TerritoryID" FOREIGN KEY ("TerritoryID") REFERENCES "Territory" ("TerritoryID");
ALTER TABLE "AssociateAccountRole" ADD CONSTRAINT "fk_AssociateAccountRole_ManagerContractID" FOREIGN KEY ("ManagerContractID") REFERENCES "ManagerContract" ("ManagerContractID");
ALTER TABLE "AssociateAccountRole" ADD CONSTRAINT "fk_AssociateAccountRole_AccountID" FOREIGN KEY ("AccountID") REFERENCES "Account" ("AccountID");
ALTER TABLE "AssociateRelation" ADD CONSTRAINT "fk_AssociateRelation_FromAssociateID" FOREIGN KEY ("FromAssociateID") REFERENCES "Associate" ("AssociateID");
ALTER TABLE "AssociateRelation" ADD CONSTRAINT "fk_AssociateRelation_ToAssociateID" FOREIGN KEY ("ToAssociateID") REFERENCES "Associate" ("AssociateID");
ALTER TABLE "Contract" ADD CONSTRAINT "fk_Contract_ProductPlanID" FOREIGN KEY ("ProductPlanID") REFERENCES "ProductPlan" ("ProductPlanID");
ALTER TABLE "Contract" ADD CONSTRAINT "fk_Contract_AccountID" FOREIGN KEY ("AccountID") REFERENCES "Account" ("AccountID");
ALTER TABLE "ContractParty" ADD CONSTRAINT "fk_ContractParty_ContractID" FOREIGN KEY ("ContractID") REFERENCES "Contract" ("ContractID");
ALTER TABLE "ContractParty" ADD CONSTRAINT "fk_ContractParty_CustomerID" FOREIGN KEY ("CustomerID") REFERENCES "Customer" ("CustomerID");
ALTER TABLE "ContractBenefit" ADD CONSTRAINT "fk_ContractBenefit_ContractID" FOREIGN KEY ("ContractID") REFERENCES "Contract" ("ContractID");
ALTER TABLE "BenefitParty" ADD CONSTRAINT "fk_BenefitParty_BenefitID" FOREIGN KEY ("BenefitID") REFERENCES "ContractBenefit" ("BenefitID");
ALTER TABLE "BenefitParty" ADD CONSTRAINT "fk_BenefitParty_CustomerID" FOREIGN KEY ("CustomerID") REFERENCES "Customer" ("CustomerID");
ALTER TABLE "ContractPremium" ADD CONSTRAINT "fk_ContractPremium_BenefitID" FOREIGN KEY ("BenefitID") REFERENCES "ContractBenefit" ("BenefitID");
ALTER TABLE "ContractPremium" ADD CONSTRAINT "fk_ContractPremium_SalesHistoryID" FOREIGN KEY ("SalesHistoryID") REFERENCES "ContractSalesHistory" ("SalesHistoryID");
ALTER TABLE "ContractSalesHistory" ADD CONSTRAINT "fk_ContractSalesHistory_ContractID" FOREIGN KEY ("ContractID") REFERENCES "Contract" ("ContractID");
ALTER TABLE "ContractSalesHistory" ADD CONSTRAINT "fk_ContractSalesHistory_ManagerContractID" FOREIGN KEY ("ManagerContractID") REFERENCES "ManagerContract" ("ManagerContractID");
ALTER TABLE "CommissionAllocation" ADD CONSTRAINT "fk_CommissionAllocation_PremiumID" FOREIGN KEY ("PremiumID") REFERENCES "ContractPremium" ("PremiumID");
ALTER TABLE "CommissionAllocation" ADD CONSTRAINT "fk_CommissionAllocation_RecipientAssociateID" FOREIGN KEY ("RecipientAssociateID") REFERENCES "Associate" ("AssociateID");
ALTER TABLE "ProductionCredit" ADD CONSTRAINT "fk_ProductionCredit_PremiumID" FOREIGN KEY ("PremiumID") REFERENCES "ContractPremium" ("PremiumID");
ALTER TABLE "ProductionCredit" ADD CONSTRAINT "fk_ProductionCredit_TerritoryID" FOREIGN KEY ("TerritoryID") REFERENCES "Territory" ("TerritoryID");
ALTER TABLE "AssociateBeneficiary" ADD CONSTRAINT "fk_AssociateBeneficiary_AssociateID" FOREIGN KEY ("AssociateID") REFERENCES "Associate" ("AssociateID");
ALTER TABLE "AssociateBeneficiary" ADD CONSTRAINT "fk_AssociateBeneficiary_CustomerID" FOREIGN KEY ("CustomerID") REFERENCES "Customer" ("CustomerID");
ALTER TABLE "AreaHealthObservation" ADD CONSTRAINT "fk_AreaHealthObservation_GeographicAreaID" FOREIGN KEY ("GeographicAreaID") REFERENCES "GeographicArea" ("GeographicAreaID");
ALTER TABLE "AreaHealthObservation" ADD CONSTRAINT "fk_AreaHealthObservation_IndicatorID" FOREIGN KEY ("IndicatorID") REFERENCES "HealthIndicator" ("IndicatorID");
ALTER TABLE "AreaHealthObservation" ADD CONSTRAINT "fk_AreaHealthObservation_DatasetID" FOREIGN KEY ("DatasetID") REFERENCES "ExternalDataset" ("DatasetID");

-- Additional integrity rules (requires review of business scenarios, not exhaustively represented):
-- 1) Account identity uniqueness within CompanyCode; source aliases must retain original snapshots.
-- 2) SalesHistoryID for a premium must refer to a sale for the same contract as BenefitID.
-- 3) Reporting hierarchy must be acyclic; contract lifecycle rules require temporal/application validation.
-- 4) Account -> GeographicArea association needs verified address evidence; do NOT infer person-level diagnoses.

ALTER TABLE "ContractPremium" ADD CONSTRAINT "ck_ContractPremium_PremiumAmount" CHECK ("PremiumAmount" >= 0);
ALTER TABLE "CommissionAllocation" ADD CONSTRAINT "ck_CommissionAllocation_CommissionAmount" CHECK ("CommissionAmount" >= 0);
ALTER TABLE "ProductionCredit" ADD CONSTRAINT "ck_ProductionCredit_CreditAmount" CHECK ("CreditAmount" >= 0);
ALTER TABLE "AssociateBeneficiary" ADD CONSTRAINT "ck_AssociateBeneficiary_Share" CHECK ("Share" BETWEEN 0 AND 1);
ALTER TABLE "AccountBilling" ADD CONSTRAINT "ck_AccountBilling_dates" CHECK ("EndDate" IS NULL OR "EndDate" >= "StartDate");
ALTER TABLE "AccountLink" ADD CONSTRAINT "ck_AccountLink_dates" CHECK ("EndDate" IS NULL OR "EndDate" >= "StartDate");
ALTER TABLE "AccountAdminAssignment" ADD CONSTRAINT "ck_AccountAdminAssignment_dates" CHECK ("EndDate" IS NULL OR "EndDate" >= "StartDate");
ALTER TABLE "AccountMember" ADD CONSTRAINT "ck_AccountMember_dates" CHECK ("EndDate" IS NULL OR "EndDate" >= "StartDate");
ALTER TABLE "CustomerRelation" ADD CONSTRAINT "ck_CustomerRelation_dates" CHECK ("EndDate" IS NULL OR "EndDate" >= "StartDate");
ALTER TABLE "AssociateAccountRole" ADD CONSTRAINT "ck_AssociateAccountRole_dates" CHECK ("EndDate" IS NULL OR "EndDate" >= "StartDate");
ALTER TABLE "ContractParty" ADD CONSTRAINT "ck_ContractParty_dates" CHECK ("EndDate" IS NULL OR "EndDate" >= "StartDate");
ALTER TABLE "GeographicArea" ADD CONSTRAINT "uq_GeographicArea_CountyFIPS" UNIQUE ("CountyFIPS");
CREATE UNIQUE INDEX "uq_AreaHealthObservation_grain" ON "AreaHealthObservation" ("DatasetID", "GeographicAreaID", "IndicatorID", "Year", "ValueType");
