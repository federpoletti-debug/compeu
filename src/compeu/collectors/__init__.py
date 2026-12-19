"""One collector per provider. Add new ones to ALL."""

from .aws import AWS
from .azure import Azure
from .cloudferro import CloudFerro
from .evroc import Evroc
from .exoscale import Exoscale
from .googlecloud import GoogleCloud
from .hetzner import Hetzner
from .ionos import Ionos
from .koyeb import Koyeb
from .leafcloud import Leafcloud
from .lyceum import Lyceum
from .nebius import Nebius
from .opentelekom import OpenTelekomCloud
from .ovhcloud import OVHcloud
from .runpod import RunPod
from .scaleway import Scaleway
from .seeweb import Seeweb
from .stackit import Stackit
from .upcloud import UpCloud
from .verda import Verda

_ORDER = (
    Scaleway,
    OVHcloud,
    Hetzner,
    Verda,
    Exoscale,
    Nebius,
    Lyceum,
    Seeweb,
    UpCloud,
    Leafcloud,
    Ionos,
    Koyeb,
    CloudFerro,
    Evroc,
    Stackit,
    OpenTelekomCloud,
    AWS,
    Azure,
    GoogleCloud,
    RunPod,
)
ALL = {c.provider: c for c in _ORDER}
