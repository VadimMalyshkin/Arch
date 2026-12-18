from formcheck_api.domain.video_rules import MB, VideoInfo, find_video_problems


def make_video(**changes) -> VideoInfo:
    fields = {"content_type": "video/mp4", "size_bytes": 80 * MB, "duration_s": 45.0, "width_px": 1080, "height_px": 1920}
    return VideoInfo(**(fields | changes))


def test_good_video_has_no_problems():
    assert find_video_problems(make_video()) == []


def test_mov_is_allowed():
    assert find_video_problems(make_video(content_type="video/quicktime")) == []


def test_limits_are_inclusive():
    assert find_video_problems(make_video(size_bytes=300 * MB, duration_s=120, width_px=720, height_px=1280)) == []


def test_every_broken_limit_is_reported():
    video = make_video(content_type="video/avi", size_bytes=301 * MB, duration_s=121, width_px=480, height_px=854)
    assert find_video_problems(video) == [
        "Поддерживаются только видео в формате MP4 или MOV",
        "Размер видео больше 300 МБ",
        "Видео длиннее 2 минут",
        "Качество видео ниже 720p",
    ]
