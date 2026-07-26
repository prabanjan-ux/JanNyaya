// Maps raw entity labels (as produced by the NER/enrichment pipeline)
// to a display group + a color drawn from the existing design tokens
// defined in global.css. Add aliases here as the backend's label set grows.

export const ENTITY_TYPE_CONFIG = {
    PERSON: { group: 'People', color: 'var(--cobalt)' },
    PER: { group: 'People', color: 'var(--cobalt)' },

    ORG: { group: 'Organizations', color: 'var(--emerald)' },
    ORGANIZATION: { group: 'Organizations', color: 'var(--emerald)' },

    COURT: { group: 'Courts', color: 'var(--crimson)' },

    GPE: { group: 'Locations', color: 'var(--gold)' },
    LOC: { group: 'Locations', color: 'var(--gold)' },
    LOCATION: { group: 'Locations', color: 'var(--gold)' },

    LAW: { group: 'Laws', color: 'var(--ink-soft)' },
    STATUTE: { group: 'Laws', color: 'var(--ink-soft)' },
}

const DEFAULT_ENTITY_CONFIG = { group: 'Other', color: 'var(--ink-muted)' }

export function getEntityConfig(label) {
    if (!label) return DEFAULT_ENTITY_CONFIG
    return ENTITY_TYPE_CONFIG[label.toUpperCase()] || DEFAULT_ENTITY_CONFIG
}

export function getEntityGroup(label) {
    return getEntityConfig(label).group
}

export function getEntityColor(label) {
    return getEntityConfig(label).color
}

// Groups a flat entities[] array into { People: [...], Organizations: [...] }
export function groupEntities(entities = []) {
    const groups = {}
    for (const entity of entities) {
        const group = getEntityGroup(entity.label)
        if (!groups[group]) groups[group] = []
        groups[group].push(entity)
    }
    return groups
}

// Groups citations[] by their `type` field (Act, Article, Rule, Section, Clause...)
export function groupCitations(citations = []) {
    const groups = {}
    for (const citation of citations) {
        const type = citation.type || 'Other'
        if (!groups[type]) groups[type] = []
        groups[type].push(citation)
    }
    return groups
}

export function formatDate(value) {
    if (!value) return 'Undated'
    const date = new Date(value)
    if (Number.isNaN(date.getTime())) return value
    return date.toLocaleDateString('en-IN', {
        day: 'numeric',
        month: 'short',
        year: 'numeric',
    })
}

// Splits `text` into an array of { text, type, id, isHighlight } fragments
// using entity/citation/money spans that carry { start, end }. Falls back
// to plain string search when offsets are unavailable.
export function buildHighlightSegments(text, spans = []) {
    if (!text) return []

    const validSpans = spans
        .filter((s) => Number.isInteger(s.start) && Number.isInteger(s.end) && s.end > s.start)
        .sort((a, b) => a.start - b.start)

    if (validSpans.length === 0) {
        return [{ text, type: null, id: null }]
    }

    const segments = []
    let cursor = 0

    for (const span of validSpans) {
        if (span.start < cursor) continue // skip overlapping spans
        if (span.start > cursor) {
            segments.push({ text: text.slice(cursor, span.start), type: null, id: null })
        }
        segments.push({
            text: text.slice(span.start, span.end),
            type: span.type,
            id: span.id,
        })
        cursor = span.end
    }

    if (cursor < text.length) {
        segments.push({ text: text.slice(cursor), type: null, id: null })
    }

    return segments
}

// Soft cross-panel matching: timeline events / relationships reference
// entities by their display text, while graph nodes are keyed by id.
// This checks whether a node's id/label matches any of the given labels.
export function nodeMatchesLabels(node, labels = []) {
    if (!labels.length) return false
    const nodeLabel = (node.label || node.id || '').toLowerCase()
    return labels.some((label) => label && nodeLabel.includes(String(label).toLowerCase()))
}
