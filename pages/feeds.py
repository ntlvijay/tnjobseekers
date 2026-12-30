import logging

from django.contrib.syndication.views import Feed
from django.db import DatabaseError
from django.templatetags.static import static
from django.urls import reverse
from django.utils.feedgenerator import Rss201rev2Feed

from seekers.models import JobRequest

logger = logging.getLogger(__name__)


class JobRequestFeed(Feed):
    feed_type = Rss201rev2Feed
    title = "வேலைPechu — job requests in Tamil Nadu"
    description = "Public job requests from people looking for work in Tamil Nadu. Replies stay public. Not a placement agency."

    @property
    def stylesheets(self):
        return [static("rss.xsl")]

    def link(self):
        return reverse("seekers:list")

    def items(self):
        try:
            return list(
                JobRequest.objects.select_related("author")
                .defer("author__password", "author__email", "author__last_login", "author__date_joined")
                .order_by("-created_at")[:40]
            )
        except DatabaseError:
            logger.warning("JobRequestFeed: database unavailable")
            return []

    def item_title(self, item):
        return item.public_title

    def item_description(self, item):
        return " ".join(item.public_description.split())[:400]

    def item_link(self, item):
        return item.get_absolute_url()

    def item_pubdate(self, item):
        return item.created_at

    def item_updateddate(self, item):
        return item.updated_at
