
import { useState } from "react";

const diseases = [
    {
        name: "Bacterial Spot",
        category: "Bacterial Disease",
        icon: "🦠",
        color: "orange",
        description:
            "A bacterial disease that affects tomato leaves and can reduce plant health and fruit quality.",
        symptoms: [
            "Small dark spots on leaves",
            "Yellow areas around lesions",
            "Spots may merge as the disease progresses"
        ],
        cause:
            "Caused by Xanthomonas bacteria, commonly spread through infected plants, splashing water and contaminated tools.",
        prevention: [
            "Use disease-free seeds and seedlings",
            "Avoid wetting leaves during irrigation",
            "Remove infected plant material",
            "Clean gardening tools regularly"
        ]
    },
    {
        name: "Early Blight",
        category: "Fungal Disease",
        icon: "🍂",
        color: "orange",
        description:
            "A common fungal disease that usually starts on older leaves and may cause premature leaf loss.",
        symptoms: [
            "Brown spots with concentric rings",
            "Yellowing around affected areas",
            "Older leaves become dry and fall"
        ],
        cause:
            "Caused by Alternaria solani. The fungus can survive in infected plant debris and spread through spores.",
        prevention: [
            "Rotate crops",
            "Remove infected leaves",
            "Water near the soil instead of over leaves",
            "Maintain good airflow between plants"
        ]
    },
    {
        name: "Late Blight",
        category: "Oomycete Disease",
        icon: "🌧️",
        color: "red",
        description:
            "A destructive tomato disease that can spread rapidly in cool, humid conditions.",
        symptoms: [
            "Large irregular dark lesions",
            "Water-soaked areas on leaves",
            "White growth may appear underneath leaves in humid conditions"
        ],
        cause:
            "Caused by Phytophthora infestans, an oomycete that spreads through airborne and water-dispersed spores.",
        prevention: [
            "Use healthy planting material",
            "Avoid prolonged leaf wetness",
            "Remove infected plants promptly",
            "Monitor plants during humid weather"
        ]
    },
    {
        name: "Leaf Mold",
        category: "Fungal Disease",
        icon: "🍃",
        color: "orange",
        description:
            "A fungal disease that commonly develops in humid environments, especially in greenhouses.",
        symptoms: [
            "Pale green or yellow patches on upper leaf surfaces",
            "Olive-green or brown growth underneath leaves",
            "Affected leaves may curl and dry"
        ],
        cause:
            "Caused by Passalora fulva, a fungus favored by high humidity and poor air circulation.",
        prevention: [
            "Improve ventilation",
            "Reduce humidity around plants",
            "Avoid overhead watering",
            "Remove infected leaves"
        ]
    },
    {
        name: "Septoria Leaf Spot",
        category: "Fungal Disease",
        icon: "🔍",
        color: "orange",
        description:
            "A leaf disease that often begins on lower leaves and can spread upward.",
        symptoms: [
            "Small circular spots",
            "Gray or tan centers with dark borders",
            "Tiny dark structures may appear inside spots"
        ],
        cause:
            "Caused by Septoria lycopersici, a fungus that spreads through splashing water and infected debris.",
        prevention: [
            "Remove infected lower leaves",
            "Avoid overhead irrigation",
            "Rotate crops",
            "Remove plant debris after harvest"
        ]
    },
    {
        name: "Spider Mites",
        category: "Pest Damage",
        icon: "🕷️",
        color: "red",
        description:
            "Tiny pests that feed on plant cells and can cause serious leaf damage when populations increase.",
        symptoms: [
            "Fine pale speckles on leaves",
            "Yellow or bronze discoloration",
            "Fine webbing on heavily infested plants"
        ],
        cause:
            "Caused by feeding activity of spider mites, particularly the two-spotted spider mite.",
        prevention: [
            "Inspect the undersides of leaves",
            "Remove heavily infested leaves",
            "Monitor plants regularly",
            "Encourage natural predators where appropriate"
        ]
    },
    {
        name: "Target Spot",
        category: "Fungal Disease",
        icon: "🎯",
        color: "orange",
        description:
            "A fungal disease that produces characteristic circular lesions on tomato leaves.",
        symptoms: [
            "Brown circular lesions",
            "Concentric rings resembling a target",
            "Yellowing and leaf loss in severe cases"
        ],
        cause:
            "Caused by Corynespora cassiicola, a fungus favored by warm and humid conditions.",
        prevention: [
            "Improve air circulation",
            "Avoid overhead irrigation",
            "Remove infected plant debris",
            "Use healthy seedlings"
        ]
    },
    {
        name: "Tomato Yellow Leaf Curl Virus",
        category: "Viral Disease",
        icon: "🧬",
        color: "red",
        description:
            "A viral disease that can severely affect tomato growth and fruit production.",
        symptoms: [
            "Upward curling of leaves",
            "Yellowing along leaf margins",
            "Stunted plant growth"
        ],
        cause:
            "Caused by Tomato yellow leaf curl virus (TYLCV), primarily transmitted by whiteflies.",
        prevention: [
            "Control whitefly populations",
            "Remove infected plants",
            "Use resistant tomato varieties",
            "Control weeds that may host the virus"
        ]
    },
    {
        name: "Tomato Mosaic Virus",
        category: "Viral Disease",
        icon: "🧬",
        color: "red",
        description:
            "A viral disease that affects tomato leaves and can reduce plant growth and fruit quality.",
        symptoms: [
            "Light and dark green mosaic patterns",
            "Leaf distortion",
            "Uneven plant growth"
        ],
        cause:
            "Caused by Tomato mosaic virus (ToMV), which can spread through contaminated tools, hands and infected plant material.",
        prevention: [
            "Use certified virus-free seeds",
            "Disinfect tools",
            "Wash hands before handling plants",
            "Remove infected plants"
        ]
    },
    {
        name: "Healthy",
        category: "Healthy Plant",
        icon: "🌱",
        color: "green",
        description:
            "A healthy tomato leaf without visible symptoms of the diseases included in the model's classification.",
        symptoms: [
            "Uniform green coloration",
            "Normal leaf shape",
            "No visible disease lesions",
            "Healthy plant growth"
        ],
        cause:
            "No visible disease symptoms detected in the uploaded image.",
        prevention: [
            "Provide adequate sunlight",
            "Water consistently",
            "Maintain good soil conditions",
            "Inspect plants regularly"
        ]
    }
];

function DiseaseLibrary() {
    const [search, setSearch] = useState("");
    const [selectedCategory, setSelectedCategory] = useState("All");

    const categories = [
        "All",
        "Fungal Disease",
        "Bacterial Disease",
        "Oomycete Disease",
        "Viral Disease",
        "Pest Damage",
        "Healthy Plant"
    ];

    const filteredDiseases = diseases.filter((disease) => {
        const matchesSearch =
            disease.name.toLowerCase().includes(search.toLowerCase());

        const matchesCategory =
            selectedCategory === "All" ||
            disease.category === selectedCategory;

        return matchesSearch && matchesCategory;
    });

    return (
        <div className="page-content disease-library">

            <div className="library-header">
                <div>
                    <h1>Disease Library</h1>
                    <p>
                        Explore the tomato leaf diseases and conditions
                        recognized by PlantCare AI.
                    </p>
                </div>

                <div className="library-count">
                    🌿 {diseases.length} categories
                </div>
            </div>

            <div className="library-filters">
                <input
                    type="text"
                    placeholder="Search diseases..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                />

                <select
                    value={selectedCategory}
                    onChange={(e) => setSelectedCategory(e.target.value)}
                >
                    {categories.map((category) => (
                        <option key={category} value={category}>
                            {category}
                        </option>
                    ))}
                </select>
            </div>

            <div className="disease-grid">
                {filteredDiseases.length === 0 ? (
                    <div className="library-empty">
                        <h3>No diseases found</h3>
                        <p>Try another search term or category.</p>
                    </div>
                ) : (
                    filteredDiseases.map((disease) => (
                        <article
                            className="disease-card"
                            key={disease.name}
                        >
                            <div className="disease-card-header">
                                <div className={`disease-icon ${disease.color}`}>
                                    {disease.icon}
                                </div>

                                <span className={`disease-category ${disease.color}`}>
                                    {disease.category}
                                </span>
                            </div>

                            <h2>{disease.name}</h2>
                            <p className="disease-description">
                                {disease.description}
                            </p>

                            <div className="disease-details">
                                <h3>Common symptoms</h3>
                                <ul>
                                    {disease.symptoms.map((symptom) => (
                                        <li key={symptom}>{symptom}</li>
                                    ))}
                                </ul>

                                <h3>Cause</h3>
                                <p>{disease.cause}</p>

                                <h3>Prevention</h3>
                                <ul>
                                    {disease.prevention.map((tip) => (
                                        <li key={tip}>{tip}</li>
                                    ))}
                                </ul>
                            </div>
                        </article>
                    ))
                )}
            </div>

            <p className="library-disclaimer">
                Note: PlantCare AI provides image-based predictions for
                educational purposes. Predictions are not a substitute
                for expert plant diagnosis.
            </p>
        </div>
    );
}

export default DiseaseLibrary;
