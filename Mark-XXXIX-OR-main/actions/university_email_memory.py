class UniversityEmailMemory:
    """
    Conserve temporairement les résultats de la dernière
    analyse des e-mails universitaires.
    """

    def __init__(self):
        self.emails = []

    def set_emails(self, emails):
        """
        Remplace la dernière analyse mémorisée.
        """
        self.emails = list(emails)

    def get_all(self):
        """
        Retourne tous les e-mails de la dernière analyse.
        """
        return list(self.emails)

    def get_by_importance(self, importance):
        """
        Retourne les e-mails correspondant
        au niveau d'importance demandé.
        """

        importance = importance.lower().strip()

        return [
            email
            for email in self.emails
            if email.get("importance", "").lower()
            == importance
        ]

    def get_normal(self):
        return self.get_by_importance("normal")

    def get_important(self):
        return self.get_by_importance("important")

    def get_urgent(self):
        return self.get_by_importance("urgent")

    def clear(self):
        """
        Efface la dernière analyse.
        """
        self.emails = []

