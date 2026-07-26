import React, { useEffect, useMemo, useRef, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import { buildHighlightSegments, getEntityColor } from './intelligenceUtils'
import styles from './DocumentExplorer.module.css'

export default function DocumentExplorer() {
    const { chunks, intelligence, selectedChunkId, selectChunk, selectEntity } = useAppStore()
    const [expanded, setExpanded] = useState(true)
    const [search, setSearch] = useState('')
    const chunkRefs = useRef({})

    useEffect(() => {
        if (selectedChunkId && chunkRefs.current[selectedChunkId]) {
            setExpanded(true)
            chunkRefs.current[selectedChunkId].scrollIntoView({ behavior: 'smooth', block: 'center' })
        }
    }, [selectedChunkId])

    const entitiesByChunk = useMemo(() => groupByChunk(intelligence?.entities), [intelligence])
    const moneyByChunk = useMemo(() => groupByChunk(intelligence?.money), [intelligence])
    const citationsByChunk = useMemo(() => groupByChunk(intelligence?.citations), [intelligence])

    const filteredChunks = useMemo(() => {
        const query = search.trim().toLowerCase()
        if (!query) return chunks
        return chunks.filter(
            (chunk) =>
                chunk.text?.toLowerCase().includes(query) ||
                chunk.section_title?.toLowerCase().includes(query)
        )
    }, [chunks, search])

    if (!chunks || chunks.length === 0) return null

    return (
        <section className={styles.panel}>
            <button className={styles.toggle} onClick={() => setExpanded((v) => !v)}>
                <div>
                    <h3>Document Explorer</h3>
                    <span className={styles.subtitle}>{chunks.length} sections</span>
                </div>
                <ChevronIcon open={expanded} />
            </button>

            <AnimatePresence>
                {expanded && (
                    <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: 'auto', opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.3 }}
                        className={styles.body}
                    >
                        <div className={styles.searchWrap}>
                            <SearchIcon />
                            <input
                                className={styles.searchInput}
                                placeholder="Search within the document..."
                                value={search}
                                onChange={(e) => setSearch(e.target.value)}
                            />
                        </div>

                        <div className={styles.chunkList}>
                            {filteredChunks.map((chunk) => {
                                const spans = buildSpans(
                                    entitiesByChunk[chunk.chunk_id],
                                    moneyByChunk[chunk.chunk_id],
                                    citationsByChunk[chunk.chunk_id]
                                )
                                const segments = buildHighlightSegments(chunk.text, spans)
                                const isActive = chunk.chunk_id === selectedChunkId

                                return (
                                    <div
                                        key={chunk.chunk_id}
                                        ref={(el) => (chunkRefs.current[chunk.chunk_id] = el)}
                                        className={`${styles.chunkCard} ${isActive ? styles.chunkCardActive : ''}`}
                                    >
                                        <div className={styles.chunkHeader}>
                                            <span className={styles.sectionTitle}>
                                                {chunk.section_title || `Section ${chunk.chunk_index + 1}`}
                                            </span>
                                            {chunk.page_numbers?.length > 0 && (
                                                <span className={styles.pageTag}>
                                                    Page {chunk.page_numbers.join(', ')}
                                                </span>
                                            )}
                                        </div>

                                        <p className={styles.chunkText}>
                                            {segments.map((segment, index) =>
                                                segment.type ? (
                                                    <mark
                                                        key={index}
                                                        className={styles.highlight}
                                                        style={{ '--mark-color': getEntityColor(segment.type) }}
                                                        onClick={() =>
                                                            selectEntity(segment.id, segment.type, [segment.text])
                                                        }
                                                    >
                                                        {segment.text}
                                                    </mark>
                                                ) : (
                                                    <React.Fragment key={index}>{segment.text}</React.Fragment>
                                                )
                                            )}
                                        </p>
                                    </div>
                                )
                            })}
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>
        </section>
    )
}

function groupByChunk(items = []) {
    const map = {}
    for (const item of items || []) {
        if (!map[item.chunk_id]) map[item.chunk_id] = []
        map[item.chunk_id].push(item)
    }
    return map
}

function buildSpans(entities = [], money = [], citations = []) {
    const entitySpans = (entities || []).map((e, i) => ({
        start: e.start,
        end: e.end,
        type: e.label,
        id: `${e.label}-${e.text}-${i}`,
        text: e.text,
    }))
    const moneySpans = (money || []).map((m, i) => ({
        start: m.start,
        end: m.end,
        type: 'MONEY',
        id: `money-${i}`,
        text: `${m.currency || ''} ${m.amount}`.trim(),
    }))
    const citationSpans = (citations || []).map((c, i) => ({
        start: c.start,
        end: c.end,
        type: 'LAW',
        id: `citation-${i}`,
        text: c.value,
    }))
    return [...entitySpans, ...moneySpans, ...citationSpans]
}

function ChevronIcon({ open }) {
    return (
        <svg
            width="15"
            height="15"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            style={{ transform: open ? 'rotate(180deg)' : 'none', transition: 'transform 200ms' }}
        >
            <polyline points="6 9 12 15 18 9" />
        </svg>
    )
}

function SearchIcon() {
    return <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" /></svg>
}
