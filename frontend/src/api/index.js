import axios from "axios";

const client = axios.create({
    baseURL: import.meta.env.VITE_API_URL || "http://localhost:5000",
    timeout: 600000,
});

const handleError = (err) => {
    throw (
        err.response?.data || {
            success: false,
            message: "Unable to connect to the backend.",
        }
    );
};

export const uploadDocument = async (file, onStageChange) => {
    const form = new FormData();
    form.append("file", file);

    const stages = [
        { label: "Validating document...", progress: 5 },
        { label: "Extracting text...", progress: 15 },
        { label: "Cleaning document...", progress: 28 },
        { label: "Chunking document...", progress: 42 },
        { label: "Enriching metadata...", progress: 55 },
        { label: "Simplifying legal document...", progress: 68 },
        { label: "Generating embeddings...", progress: 82 },
        { label: "Building search index...", progress: 95 },
    ];

    let stageIndex = 0;

    const interval = setInterval(() => {
        if (stageIndex < stages.length) {
            onStageChange?.(stages[stageIndex]);
            stageIndex++;
        }
    }, 2500);

    try {
        const res = await client.post("/upload", form, {
            headers: {
                "Content-Type": "multipart/form-data",
            },
        });

        clearInterval(interval);

        onStageChange?.({
            label: "Completed",
            progress: 100,
        });

        return res.data;
    } catch (err) {
        clearInterval(interval);
        handleError(err);
    }
};

export const sendChatMessage = async (query) => {
    try {
        const res = await client.post("/query", {
            query,
        });

        return res.data;
    } catch (err) {
        handleError(err);
    }
};

export const translateText = async (text, language) => {
    try {
        const res = await client.post("/translate", {
            text,
            language,
        });

        return res.data.translated_text;
    } catch (err) {
        handleError(err);
    }
};

export const checkBackendHealth = async () => {
    try {
        const res = await client.get("/health");
        return res.data;
    } catch (err) {
        handleError(err);
    }
};