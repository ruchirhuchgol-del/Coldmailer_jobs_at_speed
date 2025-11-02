# Import all page modules to make them available for the main application
from . import Dashboard as Dashboard
from . import Profile as Profile
from . import Portfolio as Portfolio
from . import Generate_Email as GenerateEmail
from . import email_tracking as email_tracking

__all__ = [
    "Dashboard",
    "Profile",
    "Portfolio",
    "GenerateEmail",
    "email_tracking"
]