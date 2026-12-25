from django.urls import path

from pages import views

app_name = "pages"

urlpatterns = [
    path("tools/ctc/", views.ctc, name="ctc"),
    path("tools/resume/", views.resume, name="resume"),
    path("districts/", views.district_index, name="district-index"),
    path("districts/<slug:district>/", views.district_detail, name="district-detail"),
    path("layoff/", views.layoff_hub, name="layoff-hub"),
    path("layoff/news/", views.layoff_news_index, name="layoff-news-index"),
    path("layoff/news/<slug:slug>/", views.layoff_news_detail, name="layoff-news-detail"),
    path("layoff/settlement/", views.layoff_settlement, name="layoff-settlement"),
    path("layoff/pf-calculator/", views.layoff_pf_calculator, name="layoff-pf-calc"),
    path("layoff/notice-buyout/", views.layoff_notice_buyout, name="layoff-notice-buyout"),
    path("layoff/tracker/", views.layoff_tracker, name="layoff-tracker"),
    path("layoff/scam-check/", views.layoff_scam_check, name="layoff-scam-check"),
    path("layoff/decoder/", views.layoff_decoder, name="layoff-decoder"),
    path("layoff/guides/<slug:slug>/", views.layoff_guide_detail, name="layoff-guide-detail"),
    path("guides/", views.guide_index, name="guide-index"),
    path("guides/<slug:slug>/", views.guide_detail, name="guide-detail"),
    path("about/", views.about, name="about"),
    path("disclaimer/", views.disclaimer, name="disclaimer"),
    path("privacy/", views.privacy, name="privacy"),
]
