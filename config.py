import os


class Config:
    # Edit NETSENTINEL_AUTHORIZED_TARGETS to add explicitly approved lab hosts.
    AUTHORIZED_TARGETS = os.environ.get(
        "NETSENTINEL_AUTHORIZED_TARGETS", "localhost,127.0.0.1,::1"
    ).split(",")
