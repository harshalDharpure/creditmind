"""Fixed, fictional profiles for a bounded public research demo."""
from app import assess

PROFILES = {
    'lower-debt': {'income': 100000, 'debt': 10000, 'amount': 300000},
    'higher-debt': {'income': 100000, 'debt': 55000, 'amount': 300000},
    'larger-loan': {'income': 100000, 'debt': 10000, 'amount': 1800000},
}

def run_scenario(name):
    if name not in PROFILES:
        raise ValueError('Choose a predefined synthetic scenario')
    profile = PROFILES[name]
    return {'scenario': name, 'profile': profile, 'assessment': assess(profile)}
