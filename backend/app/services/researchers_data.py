"""Curated list of influential AI/ML/Data Science researchers.

These are researchers who have made significant contributions to the field.
The Semantic Scholar IDs are used to fetch their latest stats.
"""

# Format: (name, s2_author_id, area_of_expertise)
TOP_RESEARCHERS = [
    # Deep Learning Pioneers
    ("Geoffrey Hinton", "1695689", "Deep Learning, Neural Networks"),
    ("Yann LeCun", "1688882", "Convolutional Networks, Self-Supervised Learning"),
    ("Yoshua Bengio", "1751762", "Deep Learning, Generative Models"),
    ("Andrew Ng", "1741101", "Machine Learning, AI Education"),

    # Transformers & NLP
    ("Ashish Vaswani", "40348417", "Transformers, Attention Mechanisms"),
    ("Jacob Devlin", "39172707", "BERT, Language Models"),
    ("Ilya Sutskever", "1757328", "Deep Learning, OpenAI"),
    ("Alec Radford", "47905600", "GPT, CLIP, Language Models"),
    ("Dario Amodei", "2528739", "AI Safety, Anthropic"),
    ("Jason Wei", "46258736", "Chain-of-Thought, LLM Reasoning"),

    # Computer Vision
    ("Fei-Fei Li", "48004138", "Computer Vision, ImageNet"),
    ("Kaiming He", "1771551", "ResNet, Computer Vision"),
    ("Ross Girshick", "1771773", "Object Detection, R-CNN"),
    ("Andrej Karpathy", "2276709", "Computer Vision, Tesla AI"),

    # Reinforcement Learning
    ("David Silver", "1700874", "Reinforcement Learning, AlphaGo"),
    ("Pieter Abbeel", "1736370", "Robotics, RL"),
    ("Sergey Levine", "1815003", "Robot Learning, RL"),
    ("Richard Sutton", "1705781", "Reinforcement Learning"),

    # Generative AI
    ("Ian Goodfellow", "2347542", "GANs, Adversarial ML"),
    ("Aditya Ramesh", "31476945", "DALL-E, Text-to-Image"),
    ("Robin Rombach", "48691596", "Stable Diffusion, Latent Diffusion"),

    # AI Safety & Alignment
    ("Stuart Russell", "1699161", "AI Safety, Foundations"),
    ("Eliezer Yudkowsky", "13106918", "AI Alignment"),

    # Recommendation Systems & Information Retrieval
    ("Jure Leskovec", "1780431", "Graph Neural Networks, Social Networks"),
    ("Christopher Manning", "144783904", "NLP, Stanford NLP"),
    ("Percy Liang", "2810411", "NLP, Foundation Models"),

    # Data Science & Statistics
    ("Michael I. Jordan", "1714528", "ML Theory, Bayesian"),
    ("Trevor Hastie", "1774805", "Statistical Learning"),
    ("Pedro Domingos", "1718331", "ML, Knowledge Discovery"),
    ("Sebastian Raschka", "1967338", "ML, Python ML"),

    # Recent LLM Contributors
    ("Hugo Touvron", "2887521", "LLaMA, Meta AI"),
    ("Tri Dao", "2064248936", "FlashAttention, Efficient ML"),
    ("Albert Gu", "49763926", "State Space Models, Mamba"),
    ("Noam Shazeer", "1830484", "Transformers, PaLM"),

    # ML Systems & MLOps
    ("Jeff Dean", "1714996", "TensorFlow, Google Brain"),
    ("Chris Re", "1750575", "Data-centric AI, Snorkel"),
    ("Matei Zaharia", "1748860", "Spark, Databricks, MLflow"),

    # Multimodal & Vision-Language
    ("Junnan Li", "46412328", "BLIP, Vision-Language"),
    ("Chunyuan Li", "2629974", "Multimodal Learning"),
]
