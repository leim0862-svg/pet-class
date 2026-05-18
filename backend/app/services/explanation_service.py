from dataclasses import dataclass, field
from typing import Any, Optional

from app.domain.classification import ClassificationResult


RISK_NOTICE = (
    "该结果仅基于声音和场景信息进行推断，不能替代兽医判断。"
    "如果宠物出现持续尖叫、明显痛苦、异常喘息、无法站立、拒食等情况，建议及时咨询专业兽医。"
)

# Templates keyed by intent value
INTENT_TEMPLATES: dict[str, dict] = {
    "alert": {
        "summary": "{pet_name} 可能正在警戒。",
        "possible_meanings": [
            "检测到{sound_type_label}，{pet_name}可能听到了门外的动静。",
            "置信度为{confidence_text}，建议关注周围环境变化。",
            "{scene_clue}",
        ],
        "suggestions": [
            "检查门口或窗户外是否有异常情况。",
            "安抚{pet_name}的情绪，避免过度紧张。",
            "如果持续吠叫不止，可以尝试转移注意力。",
        ],
    },
    "hungry": {
        "summary": "{pet_name} 可能想吃东西。",
        "possible_meanings": [
            "检测到{sound_type_label}，{pet_name}可能是在讨食。",
            "置信度为{confidence_text}，通常饥饿相关的叫声比较有规律。",
            "{scene_clue}",
        ],
        "suggestions": [
            "检查食盆是否空了，考虑补充食物。",
            "确认是否到了日常喂食时间。",
            "注意控制零食量，避免过度喂食。",
        ],
    },
    "attention_seeking": {
        "summary": "{pet_name} 可能在求关注。",
        "possible_meanings": [
            "检测到{sound_type_label}，{pet_name}可能想要互动。",
            "置信度为{confidence_text}，这种叫声通常表示想要陪伴。",
            "{scene_clue}",
        ],
        "suggestions": [
            "尝试和{pet_name}玩耍一会儿。",
            "给予适当的抚摸和关注。",
            "检查是否有玩具可以提供给{pet_name}。",
        ],
    },
    "defensive": {
        "summary": "{pet_name} 可能处于防御状态。",
        "possible_meanings": [
            "检测到{sound_type_label}，{pet_name}可能感受到了威胁。",
            "置信度为{confidence_text}，防御行为通常伴随身体紧绷。",
            "{scene_clue}",
        ],
        "suggestions": [
            "移除可能让{pet_name}感到威胁的因素。",
            "给{pet_name}留出安全空间，不要强迫接触。",
            "观察是否有陌生人或动物靠近。",
        ],
    },
    "anxious": {
        "summary": "{pet_name} 可能有些焦虑。",
        "possible_meanings": [
            "检测到{sound_type_label}，{pet_name}可能感到不安。",
            "置信度为{confidence_text}，焦虑可能由环境变化引起。",
            "{scene_clue}",
        ],
        "suggestions": [
            "尝试安抚{pet_name}，用温和的语气说话。",
            "保持环境安静，减少刺激因素。",
            "如果焦虑持续，建议咨询兽医。",
        ],
    },
    "excited": {
        "summary": "{pet_name} 可能比较兴奋。",
        "possible_meanings": [
            "检测到{sound_type_label}，{pet_name}可能非常兴奋。",
            "置信度为{confidence_text}，兴奋通常由期待的事物引起。",
            "{scene_clue}",
        ],
        "suggestions": [
            "引导{pet_name}消耗多余的精力，比如散步或玩耍。",
            "避免过度刺激，适当让{pet_name}冷静下来。",
            "利用兴奋状态进行正向训练。",
        ],
    },
    "uncomfortable": {
        "summary": "{pet_name} 可能不太舒服。",
        "possible_meanings": [
            "检测到{sound_type_label}，{pet_name}可能身体不适。",
            "置信度为{confidence_text}，不舒服的声音通常比较低沉。",
            "{scene_clue}",
        ],
        "suggestions": [
            "仔细观察{pet_name}的行为是否有异常。",
            "检查食欲和排便是否正常。",
            "如症状持续或加重，请及时就医。",
        ],
    },
    "unknown": {
        "summary": "暂时无法判断{pet_name}的具体状态。",
        "possible_meanings": [
            "检测到的声音类型为{sound_type_label}，无法明确判断意图。",
            "置信度仅为{confidence_text}，结果仅供参考。",
            "{scene_clue}",
        ],
        "suggestions": [
            "继续观察{pet_name}的行为变化。",
            "如有异常，可以再次录制声音进行分析。",
            "结合场景和其他行为综合判断。",
        ],
    },
}


@dataclass
class ExplanationResult:
    summary: str
    possible_meanings: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)
    risk_notice: str = RISK_NOTICE


class TemplateExplanationService:
    def generate(
        self,
        classification: ClassificationResult,
        pet_profile: Optional[Any] = None,
        scene_text: Optional[str] = None,
        audio_quality: Optional[str] = None,
    ) -> ExplanationResult:
        pet_name = pet_profile.name if pet_profile else "它"
        sound_type_label = classification.sound_type_label
        confidence_text = classification.confidence_text
        scene_clue = (
            f"场景信息：{scene_text}" if scene_text else "暂无场景信息辅助判断。"
        )

        intent = classification.intent
        template = INTENT_TEMPLATES.get(intent, INTENT_TEMPLATES["unknown"])

        summary = template["summary"].format(
            pet_name=pet_name,
            sound_type_label=sound_type_label,
            confidence_text=confidence_text,
        )

        possible_meanings = [
            m.format(
                pet_name=pet_name,
                sound_type_label=sound_type_label,
                confidence_text=confidence_text,
                scene_clue=scene_clue,
            )
            for m in template["possible_meanings"]
        ]

        suggestions = [
            s.format(pet_name=pet_name) for s in template["suggestions"]
        ]

        # Audio quality handling
        if audio_quality in ("too_quiet", "noisy"):
            summary = f"[注意：音频质量不佳，结果可信度较低] {summary}"

        return ExplanationResult(
            summary=summary,
            possible_meanings=possible_meanings,
            suggestions=suggestions,
            risk_notice=RISK_NOTICE,
        )
