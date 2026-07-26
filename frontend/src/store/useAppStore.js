import { create } from "zustand";

export const useAppStore = create((set, get) => ({

    uploadState: "idle", // idle | processing | completed | error
    uploadError: null,

    processingStage: null,
    processingProgress: 0,

    document: null,
    statistics: null,
    index: null,

    simplifiedText: "",
    legalTerms: [],
    warnings: [],
    chunks: [],

    // ---------------- Intelligence Workspace data ----------------
    intelligence: null,        // { entities, dates, money, citations, case_numbers }
    relationships: [],         // relationships[]
    timeline: [],              // events[]
    graph: { nodes: [], edges: [] },

    // ---------------- Intelligence Workspace sync state ----------------
    selectedEntityId: null,    // id of entity/node currently focused
    selectedEntityType: null,
    selectedChunkId: null,     // chunk currently focused / scrolled to
    selectedTimelineEventId: null,
    highlightedEntityIds: [],  // soft-matched labels highlighted across panels
    entityDrawerOpen: false,

    graphSearchQuery: "",
    graphEntityTypeFilters: [],
    graphRelationFilters: [],

    activeTab: "summary",
    sidebarOpen: false,
    glossaryOpen: false,

    chatHistory: [],
    chatLoading: false,

    setUploadState: (state) =>
        set({
            uploadState: state,
        }),

    setUploadError: (error) =>
        set({
            uploadError: error,
        }),

    setProcessingStage: (stage) =>
        set({
            processingStage: stage,
        }),

    setProcessingProgress: (progress) =>
        set({
            processingProgress: progress,
        }),

    setDocumentData: (data) =>
        set({
            document: data.document || null,
            statistics: data.statistics || null,
            index: data.index || null,

            simplifiedText: data.content?.simplified_text || "",
            legalTerms: data.content?.legal_terms || [],
            warnings: data.content?.warnings || [],
            chunks: data.content?.chunks || [],

            intelligence: data.intelligence || null,
            relationships: data.relationships?.relationships || [],
            timeline: data.timeline?.events || [],
            graph: data.graph || { nodes: [], edges: [] },

            selectedEntityId: null,
            selectedEntityType: null,
            selectedChunkId: null,
            selectedTimelineEventId: null,
            highlightedEntityIds: [],
            entityDrawerOpen: false,
            graphSearchQuery: "",
            graphEntityTypeFilters: [],
            graphRelationFilters: [],

            uploadState: "completed",
            processingStage: null,
            processingProgress: 100,
            uploadError: null,
            chatHistory: [],
        }),

    setActiveTab: (tab) =>
        set({
            activeTab: tab,
        }),

    setSidebarOpen: (value) =>
        set({
            sidebarOpen: value,
        }),

    setGlossaryOpen: (value) =>
        set({
            glossaryOpen: value,
        }),

    addChatMessage: (message) =>
        set((state) => ({
            chatHistory: [...state.chatHistory, message],
        })),

    setChatLoading: (loading) =>
        set({
            chatLoading: loading,
        }),

    // ---------------- Intelligence Workspace actions ----------------

    // Focus a single entity/node — used by Graph, Entity Explorer,
    // Relationship Explorer and Document Explorer to stay in sync.
    selectEntity: (entityId, entityType, relatedLabels = []) =>
        set({
            selectedEntityId: entityId,
            selectedEntityType: entityType,
            highlightedEntityIds: relatedLabels,
            entityDrawerOpen: true,
        }),

    closeEntityDrawer: () =>
        set({
            entityDrawerOpen: false,
        }),

    selectChunk: (chunkId) =>
        set({
            selectedChunkId: chunkId,
        }),

    selectTimelineEvent: (eventId, relatedLabels = []) =>
        set({
            selectedTimelineEventId: eventId,
            highlightedEntityIds: relatedLabels,
        }),

    clearHighlights: () =>
        set({
            highlightedEntityIds: [],
            selectedTimelineEventId: null,
        }),

    setGraphSearchQuery: (query) =>
        set({
            graphSearchQuery: query,
        }),

    toggleGraphEntityFilter: (type) =>
        set((state) => {
            const exists = state.graphEntityTypeFilters.includes(type);
            return {
                graphEntityTypeFilters: exists
                    ? state.graphEntityTypeFilters.filter((t) => t !== type)
                    : [...state.graphEntityTypeFilters, type],
            };
        }),

    toggleGraphRelationFilter: (relation) =>
        set((state) => {
            const exists = state.graphRelationFilters.includes(relation);
            return {
                graphRelationFilters: exists
                    ? state.graphRelationFilters.filter((r) => r !== relation)
                    : [...state.graphRelationFilters, relation],
            };
        }),

    clearGraphFilters: () =>
        set({
            graphSearchQuery: "",
            graphEntityTypeFilters: [],
            graphRelationFilters: [],
        }),

    resetAll: () =>
        set({
            uploadState: "idle",
            uploadError: null,

            processingStage: null,
            processingProgress: 0,

            document: null,
            statistics: null,
            index: null,

            simplifiedText: "",
            legalTerms: [],
            warnings: [],
            chunks: [],

            intelligence: null,
            relationships: [],
            timeline: [],
            graph: { nodes: [], edges: [] },

            selectedEntityId: null,
            selectedEntityType: null,
            selectedChunkId: null,
            selectedTimelineEventId: null,
            highlightedEntityIds: [],
            entityDrawerOpen: false,
            graphSearchQuery: "",
            graphEntityTypeFilters: [],
            graphRelationFilters: [],

            activeTab: "summary",

            chatHistory: [],
            chatLoading: false,

            sidebarOpen: false,
            glossaryOpen: false,
        }),
}));
