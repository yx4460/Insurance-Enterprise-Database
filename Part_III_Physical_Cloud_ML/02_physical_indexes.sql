-- Proposed physical indexes for Part III; create after base schema.
-- No benchmark improvements are claimed until tested against PostgreSQL data.
CREATE INDEX IF NOT EXISTS idx_accountmember_customer_start ON "AccountMember" ("CustomerID", "StartDate");
CREATE INDEX IF NOT EXISTS idx_contractbenefit_contract ON "ContractBenefit" ("ContractID");
CREATE INDEX IF NOT EXISTS idx_premium_benefit ON "ContractPremium" ("BenefitID");
CREATE INDEX IF NOT EXISTS idx_premium_orig_sale ON "ContractPremium" ("SalesHistoryID");
CREATE INDEX IF NOT EXISTS idx_managercontract_writing ON "ManagerContract" ("WritingNumberID");
CREATE INDEX IF NOT EXISTS idx_obs_geog_indicator ON "AreaHealthObservation" ("GeographicAreaID", "IndicatorID", "Year");
-- Regular small-to-medium demo tables: partitioning/clustering deferred until real volume supports it.
