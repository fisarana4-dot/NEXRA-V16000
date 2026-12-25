from company_schema import CompanyRecord


class LeadClassifier:
    @staticmethod
    def rank(record: CompanyRecord) -> int:
        s = 40 if record.email else 0
        ind = record.industry.lower()
        r = 30 if "ai" in ind else 0
        return s + r + (30 if "saas" in ind else 0)
