import { useCallback } from "react";
import { sendChatMessage } from "../api";
import { useAppStore } from "../store/useAppStore";

export function useChat() {
    const { addChatMessage, setChatLoading } = useAppStore();

    const sendMessage = useCallback(
        async (text) => {
            const query = text.trim();

            if (!query) return;

            // Add user message
            addChatMessage({
                role: "user",
                content: query,
            });

            setChatLoading(true);

            try {
                const response = await sendChatMessage(query);

                if (!response.success) {
                    throw new Error(
                        response.message || "Failed to retrieve an answer."
                    );
                }

                addChatMessage({
                    role: "assistant",
                    content: response.answer,
                    sources: response.sources ?? [],
                    retrieval: response.retrieval ?? {},
                });
            } catch (error) {
                console.error("Chat Error:", error);

                addChatMessage({
                    role: "assistant",
                    content:
                        error.message ||
                        "Sorry, I couldn't retrieve an answer from the document. Please try again.",
                    error: true,
                });
            } finally {
                setChatLoading(false);
            }
        },
        [addChatMessage, setChatLoading]
    );

    return {
        sendMessage,
    };
}