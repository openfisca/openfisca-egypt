"""OpenFisca model of Egypt: personal income tax (Law No. 91 of 2005) and employee social insurance
contributions (Law No. 148 of 2019). Every parameter value cites the text that sets it."""

import os

from openfisca_core.taxbenefitsystems import TaxBenefitSystem

from openfisca_egypt import entities

COUNTRY_DIR = os.path.dirname(os.path.abspath(__file__))


class CountryTaxBenefitSystem(TaxBenefitSystem):
    def __init__(self):
        super().__init__(entities.entities)
        self.add_variables_from_directory(os.path.join(COUNTRY_DIR, "variables"))
        self.load_parameters(os.path.join(COUNTRY_DIR, "parameters"))
