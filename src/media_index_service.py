from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from infrai_client import ImageMetadataRequest, InfraiClient


@dataclass(frozen=True)
class MediaRecord:
    asset_id: str
    width: int
    height: int
    format: str
    donor_receipt: str
    volunteer_reminder: str
    campaign_report: str


def index_media(asset_id: str, image_ref: str, client: InfraiClient) -> MediaRecord:
    """Build operational messages from real dimensions and format metadata."""
    metadata: dict[str, Any] = client.image_metadata(ImageMetadataRequest(image=image_ref))
    width, height = int(metadata["width"]), int(metadata["height"])
    image_format = str(metadata["format"])
    orientation = "landscape" if width >= height else "portrait"
    return MediaRecord(
        asset_id=asset_id,
        width=width,
        height=height,
        format=image_format,
        donor_receipt=f"Receipt asset {asset_id}: {width}x{height} {image_format}.",
        volunteer_reminder=f"Review {asset_id} ({orientation}) before the next volunteer shift.",
        campaign_report=f"{asset_id} is {width}x{height} {image_format}; indexed by image metadata.",
    )


def prepare_storage(client: InfraiClient, bucket: str = "nonprofit-media") -> list[dict[str, Any]]:
    client.create_bucket(bucket)
    return client.list_objects(bucket)
