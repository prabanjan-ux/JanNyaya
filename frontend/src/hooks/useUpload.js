import { useCallback } from "react";
import { uploadDocument } from "../api";
import { useAppStore } from "../store/useAppStore";

export function useUpload() {
    const {
        setUploadState,
        setUploadError,
        setProcessingStage,
        setProcessingProgress,
        setDocumentData,
        resetAll,
    } = useAppStore();

    const startUpload = useCallback(
        async (file) => {

            if (!file) {
                setUploadError("Please select a document to upload.");
                return;
            }

            // Reset previous application state
            resetAll();

            // Start upload
            setUploadState("processing");

            try {

                const response = await uploadDocument(
                    file,
                    ({ label, progress }) => {
                        setProcessingStage(label);
                        setProcessingProgress(progress);
                    }
                );

                // Store backend response
                setDocumentData(response);

                // Upload completed
                setUploadState("completed");

            } catch (error) {

                console.error("Upload Error:", error);

                setUploadState("error");

                setUploadError(
                    error?.message ||
                    "Failed to process the uploaded document."
                );
            }
        },
        [
            resetAll,
            setUploadState,
            setUploadError,
            setProcessingStage,
            setProcessingProgress,
            setDocumentData,
        ]
    );

    return {
        startUpload,
    };
}