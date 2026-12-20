
DISEASE_KNOWLEDGE = {

    "Early Blight": {
        "cause": "Fungal infection",
        "natural": [
            "Remove affected lower leaves",
            "Use suitable Trichoderma-based products",
            "Use approved Bacillus-based biofungicides",
            "Apply clean mulch to reduce soil splash",
            "Avoid overhead irrigation"
        ],
        "chemical": [
            "Locally approved early blight fungicide",
            "Consult agricultural officer for selection"
        ],
        "prevention": [
            "Maintain proper plant spacing",
            "Practice crop rotation",
            "Avoid prolonged leaf wetness"
        ]
    },

    "Late Blight": {
        "cause": "Oomycete infection",
        "natural": [
            "Isolate affected plants",
            "Remove infected plant material safely",
            "Improve airflow",
            "Avoid overhead irrigation"
        ],
        "chemical": [
            "Locally approved late blight fungicide",
            "Seek urgent agricultural expert advice"
        ],
        "prevention": [
            "Use disease-free planting material",
            "Monitor during cool and wet conditions"
        ]
    },

    "Bacterial Spot": {
        "cause": "Bacterial infection",
        "natural": [
            "Remove affected plant material",
            "Use approved Bacillus-based biocontrol",
            "Disinfect agricultural tools",
            "Avoid handling wet plants"
        ],
        "chemical": [
            "Approved copper-based bactericide where suitable"
        ],
        "prevention": [
            "Use disease-free seeds",
            "Avoid overhead irrigation",
            "Practice crop rotation"
        ]
    },

    "Leaf Mold": {
        "cause": "Fungal infection",
        "natural": [
            "Improve ventilation",
            "Remove affected leaves",
            "Reduce excessive humidity"
        ],
        "chemical": [
            "Approved leaf mold fungicide"
        ],
        "prevention": [
            "Maintain plant spacing",
            "Use resistant varieties"
        ]
    },

    "Septoria Leaf Spot": {
        "cause": "Fungal infection",
        "natural": [
            "Remove infected lower leaves",
            "Apply clean mulch",
            "Use suitable biological fungicides"
        ],
        "chemical": [
            "Approved Septoria fungicide"
        ],
        "prevention": [
            "Avoid water splashing",
            "Practice crop rotation"
        ]
    },

    "Target Spot": {
        "cause": "Fungal infection",
        "natural": [
            "Remove infected plant material",
            "Improve air circulation",
            "Reduce prolonged leaf wetness"
        ],
        "chemical": [
            "Approved target spot fungicide"
        ],
        "prevention": [
            "Maintain proper plant spacing",
            "Remove infected crop residues"
        ]
    },

    "Mosaic Virus": {
        "cause": "Viral infection",
        "natural": [
            "Isolate infected plants",
            "Remove confirmed infected plants",
            "Disinfect tools",
            "Use virus-free planting material"
        ],
        "chemical": [
            "No chemical treatment cures the virus"
        ],
        "prevention": [
            "Use resistant varieties",
            "Maintain field hygiene"
        ]
    },

    "Yellow Leaf Curl Virus": {
        "cause": "Viral infection spread by whiteflies",
        "natural": [
            "Use yellow sticky traps for monitoring",
            "Use suitable insect-proof nets",
            "Manage whiteflies using approved biocontrol",
            "Remove confirmed infected plants"
        ],
        "chemical": [
            "Approved whitefly control products if required",
            "No chemical treatment cures the virus"
        ],
        "prevention": [
            "Use resistant varieties",
            "Monitor whitefly population"
        ]
    },

    "Spider Mites": {
        "cause": "Mite infestation",
        "natural": [
            "Use suitable predatory mites",
            "Use approved neem-based products",
            "Reduce plant water stress"
        ],
        "chemical": [
            "Approved crop-specific miticide"
        ],
        "prevention": [
            "Inspect leaf undersides regularly",
            "Reduce excessive dust"
        ]
    },

    "Healthy": {
        "cause": "No classified disease detected",
        "natural": [
            "Maintain balanced irrigation",
            "Monitor soil nutrient levels",
            "Maintain field hygiene"
        ],
        "chemical": [
            "No disease treatment indicated"
        ],
        "prevention": [
            "Monitor plant health regularly"
        ]
    }
}


def recommend_treatment(leaf_result):

    if not leaf_result.get("success"):
        return {
            "success": False,
            "message": "Leaf analysis failed"
        }

    disease = leaf_result["disease"]
    confidence = leaf_result["confidence"]

    if leaf_result["status"] == "Uncertain" or confidence < 75:
        return {
            "success": False,
            "message": "Uncertain prediction. Upload a clearer image.",
            "natural": [],
            "chemical": []
        }

    knowledge = DISEASE_KNOWLEDGE.get(disease)

    if knowledge is None:
        return {
            "success": False,
            "message": "Disease not supported"
        }

    return {
        "success": True,
        "crop": leaf_result["crop"],
        "disease": disease,
        "confidence": confidence,
        "cause": knowledge["cause"],

        "priority_1": {
            "type": "Natural and Biological Management",
            "recommendations": knowledge["natural"]
        },

        "priority_2": {
            "type": "Chemical Management",
            "recommendations": knowledge["chemical"]
        },

        "prevention": knowledge["prevention"],

        "warning": (
            "AI prediction is not a confirmed diagnosis. "
            "Verify disease and follow locally approved "
            "product labels before treatment."
        )
    }
