/**
 * Knowledge Base (Tier 3)
 * Contains static facts, the question pool, and pattern mappings for the inference engine.
 */

const KNOWLEDGE_BASE = {
    // Static response mappings (General small talk)
    smallTalk: {
        "hello": "Hi there! I'm ready to start when you are. Are you ready for your interview?",
        "hi": "Hello! Let's get down to business. Ready to begin?",
        "who are you": "I'm Sarah, your AI interview coach. I specialize in software engineering hiring processes.",
        "how are you": "I'm functioning perfectly! Ready to help you land that job.",
        "thank you": "You're very welcome. Good luck!",
        "thanks": "No problem at all.",
        "nervous": "It's totally normal to be nervous! That's why we're here to practice. You're going to do great.",
        "scared": "Don't be scared! I'm just an AI. Think of this as a safe space to make mistakes.",
        "excited": "That's the spirit! Let's channel that energy into some great answers.",
        "good": "Glad to hear it! Being in a good headspace is half the battle.",
        "fine": "Just fine? Let's see if we can get you feeling 'Great' by the end of this session!",
        "tired": "I hear you. Coding is exhausting! Take a deep breath, and let's try a few questions."
    },

    // Discovery phase questions to build a user profile
    discoveryQuestions: [
        { key: "education", text: "I'd love to know about your background first. What did you study, and did you enjoy it?" },
        { key: "track", text: "Great. Now, what kind of interview are we preparing for today? Are you looking for a role in the 'Industry' (Software Engineer, etc.) or 'Academic' (Lecturer, Tutor) track?" },
        { key: "interest", text: "That's interesting! What was it that first sparked your interest in the IT field?" },
        { key: "experience", text: "I remember my first junior role—it was a bit of a whirlwind! How many years have you been in the industry, or are you just getting started?" },
        { key: "targetRole", text: "And what's the dream job right now? Are you looking for Frontend, Backend, or maybe something in AI?" },
        { key: "topSkill", text: "In your opinion, what's your absolute 'superpower' skill? The one where you feel most confident?" },
        { key: "struggle", text: "Last one before we practice—what part of the interview process usually gives you the most 'jitters'? Is it the live coding or the behavioral questions?" }
    ],

    // Personality nuggets to make her feel real
    personality: [
        "I've sat on both sides of the interview table for 10 years, so I know exactly how you feel.",
        "Tech is 20% what you know and 80% how you explain it. We'll work on that today.",
        "Don't worry if you stumble. Even senior architects forget the syntax for a basic loop sometimes!"
    ],

    // The Interview Question Tracks
    questions: {
        industry: [
            {
                id: 1,
                category: "behavioral",
                text: "Tell me about a time you faced a difficult technical challenge. How did you resolve it?",
                idealKeywords: ["debug", "research", "documentation", "testing", "team", "solution"],
                advice: "In the future, make sure to mention specific tools you used for debugging or research."
            },
            {
                id: 2,
                category: "teamwork",
                text: "How do you handle conflict within a software development team?",
                idealKeywords: ["communication", "listen", "compromise", "meeting", "professional", "resolution"],
                advice: "Try to focus more on 'Active Listening' next time; it's a key soft skill for developers."
            },
            {
                id: 3,
                category: "technical",
                text: "If you were asked to explain 'Technical Debt' to a non-technical stakeholder, what would you say?",
                idealKeywords: ["speed", "quality", "clean code", "refactor", "future cost", "shortcut"],
                advice: "You might want to mention the long-term 'cost' or 'interest' of taking shortcuts."
            }
        ],
        academic: [
            {
                id: 1,
                category: "teaching",
                text: "How would you explain a complex concept like 'Recursion' to a first-year IT student?",
                idealKeywords: ["analogy", "base case", "stack", "visual", "simple", "break down"],
                advice: "When teaching, always start with a real-world analogy (like Russian nesting dolls) before the code."
            },
            {
                id: 2,
                category: "student-management",
                text: "How do you handle a student who is consistently failing assignments but says they are trying their best?",
                idealKeywords: ["empathy", "office hours", "resources", "feedback", "scaffolding", "support"],
                advice: "Focus on 'scaffolding'—breaking the assignment into smaller, manageable chunks for the student."
            },
            {
                id: 3,
                category: "curriculum",
                text: "The IT industry moves fast. How do you ensure your curriculum stays relevant for students?",
                idealKeywords: ["industry trends", "modern tools", "feedback", "continuous learning", "github", "stack overflow"],
                advice: "Mentioning active participation in industry forums or GitHub shows you teach the 'real world,' not just textbooks."
            }
        ]
    },

    // Default responses when no mapping is found
    fallback: "That's an interesting perspective. Could you elaborate a bit more on that?"
};
