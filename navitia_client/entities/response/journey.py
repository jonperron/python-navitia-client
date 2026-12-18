from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Optional, Sequence

from navitia_client.entities.response.display_information import DisplayInformation
from navitia_client.entities.response.link import Link
from navitia_client.entities.response.path import Path
from navitia_client.entities.response.pathway import Pathway
from navitia_client.entities.response.place import Place
from navitia_client.entities.response.stop_datetime import StopDateTime
from navitia_client.entities.response.ticket import Fare


class ParkMode(Enum):
    NONE = "none"
    ON_STREET = "on_street"
    PARK_AND_RIDE = "park_and_ride"


class SectionType(Enum):
    PUBLIC_TRANSPORT = "public_transport"
    STREET_NETWORK = "street_network"
    WAITING = "waiting"
    STAY_IN = "stay_in"
    TRANSFER = "transfer"
    CROW_FLY = "crow_fly"
    ON_DEMAND_TRANSPORT = "on_demand_transport"
    BSS_RENT = "bss_rent"
    BSS_PUT_BACK = "bss_put_back"
    BOARDING = "boarding"
    ALIGHTING = "alighting"
    PARK = "park"
    RIDESHARING = "ridesharing"


class SectionAdditionalInformation(Enum):
    REGULAR = "regular"
    HAS_DATE_TIME_ESTIMATED = "has_date_time_estimated"
    ODT_WITH_STOP_TIME = "odt_with_stop_time"
    ODT_WITH_STOP_POINT = "odt_with_stop_point"
    ODT_WITH_ZONE = "odt_with_zone"


class SectionTransferType(Enum):
    WALKING = "walking"
    STAY_IN = "stay_in"


@dataclass
class Section:
    type: SectionType
    id: str
    mode: Optional[str]
    duration: int
    from_: Optional[Place]
    to: Optional[Place]
    links: Sequence[Link]
    display_informations: Optional[DisplayInformation]
    additional_informations: Optional[SectionAdditionalInformation]
    geojson: Optional[Any]
    path: Optional[Sequence[Path]]
    transfer_type: Optional[SectionTransferType]
    departure_date_time: datetime
    arrival_date_time: datetime
    stop_date_times: Optional[Sequence[StopDateTime]] = None
    base_departure_date_time: Optional[datetime] = None
    base_arrival_date_time: Optional[datetime] = None
    # every value; `additional_informations` keeps only the first one
    additional_informations_list: Optional[Sequence[SectionAdditionalInformation]] = (
        None
    )
    # pathways walked to reach or leave the platform (walking sections)
    vias: Optional[Sequence[Pathway]] = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "Section":
        additional_informations = (
            [
                SectionAdditionalInformation(value)
                for value in payload["additional_informations"]
                # skip values newer than this enum
                if value in SectionAdditionalInformation
            ]
            if "additional_informations" in payload
            else None
        )
        return cls(
            type=SectionType(payload["type"]),
            id=payload["id"],
            mode=payload.get("mode"),
            duration=payload["duration"],
            from_=Place.from_payload(payload["from"]) if "from" in payload else None,
            to=Place.from_payload(payload["to"]) if "to" in payload else None,
            links=[Link.from_payload(data) for data in payload["links"]],
            display_informations=DisplayInformation.from_payload(
                payload["display_informations"]
            )
            if "display_informations" in payload
            else None,
            additional_informations=additional_informations[0]
            if additional_informations
            else None,
            geojson=payload.get("geojson"),
            path=[Path.from_payload(data) for data in payload["path"]]
            if "path" in payload
            else None,
            transfer_type=SectionTransferType(payload["transfer_type"])
            if "transfer_type" in payload
            else None,
            departure_date_time=datetime.strptime(
                payload["departure_date_time"], "%Y%m%dT%H%M%S"
            ),
            arrival_date_time=datetime.strptime(
                payload["arrival_date_time"], "%Y%m%dT%H%M%S"
            ),
            stop_date_times=[
                StopDateTime.from_payload(data) for data in payload["stop_date_times"]
            ]
            if "stop_date_times" in payload
            else None,
            base_departure_date_time=datetime.strptime(
                payload["base_departure_date_time"], "%Y%m%dT%H%M%S"
            )
            if "base_departure_date_time" in payload
            else None,
            base_arrival_date_time=datetime.strptime(
                payload["base_arrival_date_time"], "%Y%m%dT%H%M%S"
            )
            if "base_arrival_date_time" in payload
            else None,
            additional_informations_list=additional_informations,
            vias=[Pathway.from_payload(data) for data in payload["vias"]]
            if "vias" in payload
            else None,
        )


@dataclass
class Journey:
    duration: int
    nb_transfers: int
    departure_date_time: datetime
    requested_date_time: datetime
    arrival_date_time: datetime
    sections: Sequence[Section]
    from_: Optional[Place]
    to_: Optional[Place]
    links: Sequence[Link]
    type: str
    fare: Optional[Fare]
    tags: Sequence[str]
    status: str

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "Journey":
        return cls(
            duration=payload["duration"],
            nb_transfers=payload["nb_transfers"],
            departure_date_time=datetime.strptime(
                payload["departure_date_time"], "%Y%m%dT%H%M%S"
            ),
            requested_date_time=datetime.strptime(
                payload["requested_date_time"], "%Y%m%dT%H%M%S"
            ),
            arrival_date_time=datetime.strptime(
                payload["arrival_date_time"], "%Y%m%dT%H%M%S"
            ),
            # isochrone journeys (only `from` or `to` set) have no sections
            sections=[
                Section.from_payload(data) for data in payload.get("sections", [])
            ],
            from_=Place.from_payload(payload["from"]) if "from" in payload else None,
            to_=Place.from_payload(payload["to"]) if "to" in payload else None,
            links=[Link.from_payload(data) for data in payload.get("links", [])],
            type=payload.get("type", ""),
            fare=Fare.from_payload(payload["fare"]) if "fare" in payload else None,
            tags=list(payload.get("tags", [])),
            status=payload.get("status", ""),
        )
