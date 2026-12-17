from media_index_service import index_media


class FakeClient:
    def image_metadata(self, request):
        assert request.image == "https://cdn.example/photo.jpg"
        return {"width": 1600, "height": 900, "format": "jpeg"}


def test_index_uses_metadata_for_orientation_and_messages():
    record = index_media("appeal-001", "https://cdn.example/photo.jpg", FakeClient())
    assert record.width == 1600
    assert record.height == 900
    assert "landscape" in record.volunteer_reminder
    assert "1600x900 jpeg" in record.campaign_report
