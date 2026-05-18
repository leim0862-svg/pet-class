from enum import Enum


class _LabelsDict:
    """Descriptor that prevents dict attributes from becoming enum members."""

    def __init__(self, labels: dict):
        self._labels = labels

    def __get__(self, obj, objtype=None):
        return self._labels


class Species(str, Enum):
    dog = "dog"
    cat = "cat"
    environment = "environment"
    human = "human"
    unknown = "unknown"

    labels = _LabelsDict({
        "dog": "狗",
        "cat": "猫",
        "environment": "环境声",
        "human": "人声",
        "unknown": "未知",
    })

    @classmethod
    def get_label(cls, value: str) -> str:
        return cls.labels.get(value, value)


class DogSoundType(str, Enum):
    short_bark = "short_bark"
    continuous_bark = "continuous_bark"
    whine = "whine"
    growl = "growl"
    howl = "howl"
    panting = "panting"
    scream = "scream"
    unknown = "unknown"

    labels = _LabelsDict({
        "short_bark": "短促吠叫",
        "continuous_bark": "连续吠叫",
        "whine": "呜咽",
        "growl": "低吼",
        "howl": "嚎叫",
        "panting": "喘息",
        "scream": "尖叫",
        "unknown": "无法判断",
    })

    @classmethod
    def get_label(cls, value: str) -> str:
        return cls.labels.get(value, value)


class CatSoundType(str, Enum):
    short_meow = "short_meow"
    long_meow = "long_meow"
    purr = "purr"
    hiss = "hiss"
    growl = "growl"
    scream = "scream"
    chirp = "chirp"
    unknown = "unknown"

    labels = _LabelsDict({
        "short_meow": "短促喵叫",
        "long_meow": "拖长喵叫",
        "purr": "呼噜",
        "hiss": "哈气",
        "growl": "低吼",
        "scream": "尖叫",
        "chirp": "颤音",
        "unknown": "无法判断",
    })

    @classmethod
    def get_label(cls, value: str) -> str:
        return cls.labels.get(value, value)


class Emotion(str, Enum):
    attention_seeking = "attention_seeking"
    hungry = "hungry"
    alert = "alert"
    anxious = "anxious"
    excited = "excited"
    relaxed = "relaxed"
    uncomfortable = "uncomfortable"
    defensive = "defensive"
    unknown = "unknown"

    labels = _LabelsDict({
        "attention_seeking": "可能在求关注",
        "hungry": "可能想吃东西",
        "alert": "可能在警戒",
        "anxious": "可能有些焦虑",
        "excited": "可能比较兴奋",
        "relaxed": "可能比较放松",
        "uncomfortable": "可能不太舒服",
        "defensive": "可能处于防御状态",
        "unknown": "暂无法判断",
    })

    @classmethod
    def get_label(cls, value: str) -> str:
        return cls.labels.get(value, value)


class Intent(str, Enum):
    attention_seeking = "attention_seeking"
    hungry = "hungry"
    alert = "alert"
    anxious = "anxious"
    excited = "excited"
    relaxed = "relaxed"
    uncomfortable = "uncomfortable"
    defensive = "defensive"
    unknown = "unknown"

    labels = _LabelsDict({
        "attention_seeking": "可能在求关注",
        "hungry": "可能想吃东西",
        "alert": "可能在警戒",
        "anxious": "可能有些焦虑",
        "excited": "可能比较兴奋",
        "relaxed": "可能比较放松",
        "uncomfortable": "可能不太舒服",
        "defensive": "可能处于防御状态",
        "unknown": "暂无法判断",
    })

    @classmethod
    def get_label(cls, value: str) -> str:
        return cls.labels.get(value, value)


class AudioQuality(str, Enum):
    good = "good"
    too_short = "too_short"
    too_long = "too_long"
    too_quiet = "too_quiet"
    noisy = "noisy"
    unsupported = "unsupported"

    labels = _LabelsDict({
        "good": "音频质量良好",
        "too_short": "音频过短",
        "too_long": "音频过长",
        "too_quiet": "声音过小",
        "noisy": "背景噪声较大",
        "unsupported": "格式不支持",
    })

    @classmethod
    def get_label(cls, value: str) -> str:
        return cls.labels.get(value, value)


class FeedbackType(str, Enum):
    accurate = "accurate"
    inaccurate = "inaccurate"
    unsure = "unsure"

    labels = _LabelsDict({
        "accurate": "准确",
        "inaccurate": "不准确",
        "unsure": "不确定",
    })

    @classmethod
    def get_label(cls, value: str) -> str:
        return cls.labels.get(value, value)
