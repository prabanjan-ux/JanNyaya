import React, { useMemo, useRef, useState, useCallback } from 'react'
import ForceGraph2D from 'react-force-graph-2d'
import { motion } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import { getEntityColor, nodeMatchesLabels } from './intelligenceUtils'
import styles from './KnowledgeGraph.module.css'

export default function KnowledgeGraph() {
    const {
        graph,
        selectedEntityId,
        highlightedEntityIds,
        graphSearchQuery,
        graphEntityTypeFilters,
        graphRelationFilters,
        setGraphSearchQuery,
        toggleGraphEntityFilter,
        toggleGraphRelationFilter,
        clearGraphFilters,
        selectEntity,
        selectChunk,
    } = useAppStore()

    const fgRef = useRef()
    const containerRef = useRef()
    const [hoveredNodeId, setHoveredNodeId] = useState(null)

    const nodeTypes = useMemo(
        () => [...new Set((graph.nodes || []).map((n) => n.type).filter(Boolean))],
        [graph.nodes]
    )
    const relationTypes = useMemo(
        () => [...new Set((graph.edges || []).map((e) => e.relation).filter(Boolean))],
        [graph.edges]
    )

    const graphData = useMemo(() => {
        const query = graphSearchQuery.trim().toLowerCase()

        let nodes = graph.nodes || []
        if (graphEntityTypeFilters.length) {
            nodes = nodes.filter((n) => graphEntityTypeFilters.includes(n.type))
        }
        if (query) {
            nodes = nodes.filter((n) => (n.label || n.id || '').toLowerCase().includes(query))
        }

        const nodeIds = new Set(nodes.map((n) => n.id))
        let edges = (graph.edges || []).filter(
            (e) => nodeIds.has(e.source) && nodeIds.has(e.target)
        )
        if (graphRelationFilters.length) {
            edges = edges.filter((e) => graphRelationFilters.includes(e.relation))
        }

        return {
            nodes: nodes.map((n) => ({ ...n })),
            links: edges.map((e) => ({ ...e })),
        }
    }, [graph, graphSearchQuery, graphEntityTypeFilters, graphRelationFilters])

    const neighborMap = useMemo(() => {
        const map = new Map()
        graphData.links.forEach((link) => {
            if (!map.has(link.source)) map.set(link.source, new Set())
            if (!map.has(link.target)) map.set(link.target, new Set())
            map.get(link.source).add(link.target)
            map.get(link.target).add(link.source)
        })
        return map
    }, [graphData])

    const activeHighlightId = hoveredNodeId || selectedEntityId

    const isNodeDimmed = useCallback(
        (node) => {
            if (highlightedEntityIds.length && !activeHighlightId) {
                return !nodeMatchesLabels(node, highlightedEntityIds)
            }
            if (!activeHighlightId) return false
            if (node.id === activeHighlightId) return false
            const neighbors = neighborMap.get(activeHighlightId)
            return !(neighbors && neighbors.has(node.id))
        },
        [activeHighlightId, neighborMap, highlightedEntityIds]
    )

    const handleNodeClick = useCallback(
        (node) => {
            selectEntity(node.id, node.type, [])
            if (node.chunk_id) selectChunk(node.chunk_id)
            if (fgRef.current) {
                fgRef.current.centerAt(node.x, node.y, 500)
                fgRef.current.zoom(3, 500)
            }
        },
        [selectEntity, selectChunk]
    )

    const paintNode = useCallback(
        (node, ctx, globalScale) => {
            const dimmed = isNodeDimmed(node)
            const isSelected = node.id === selectedEntityId
            const isSoftHighlighted = nodeMatchesLabels(node, highlightedEntityIds)
            const radius = isSelected ? 7 : 5.5
            const color = getEntityColor(node.type).replace('var(', '').replace(')', '')

            ctx.globalAlpha = dimmed ? 0.18 : 1
            ctx.beginPath()
            ctx.arc(node.x, node.y, radius, 0, 2 * Math.PI)
            ctx.fillStyle = resolveCssVar(color)
            ctx.fill()

            if (isSelected || isSoftHighlighted) {
                ctx.lineWidth = 2
                ctx.strokeStyle = resolveCssVar('--gold')
                ctx.stroke()
            }

            const label = node.label || node.id
            const fontSize = Math.max(10 / globalScale, 3)
            ctx.font = `${fontSize}px DM Sans, sans-serif`
            ctx.textAlign = 'center'
            ctx.textBaseline = 'top'
            ctx.fillStyle = dimmed ? 'rgba(42,40,37,0.35)' : resolveCssVar('--ink-mid')
            ctx.fillText(label, node.x, node.y + radius + 2)

            ctx.globalAlpha = 1
        },
        [isNodeDimmed, selectedEntityId, highlightedEntityIds]
    )

    const zoomIn = () => fgRef.current?.zoom(fgRef.current.zoom() * 1.4, 300)
    const zoomOut = () => fgRef.current?.zoom(fgRef.current.zoom() / 1.4, 300)
    const resetView = () => fgRef.current?.zoomToFit(400, 40)

    return (
        <motion.section className={styles.panel} layout>
            <div className={styles.toolbar}>
                <div className={styles.searchWrap}>
                    <SearchIcon />
                    <input
                        className={styles.searchInput}
                        placeholder="Search nodes..."
                        value={graphSearchQuery}
                        onChange={(e) => setGraphSearchQuery(e.target.value)}
                    />
                </div>

                <div className={styles.zoomControls}>
                    <button className={styles.zoomBtn} onClick={zoomIn} title="Zoom in">+</button>
                    <button className={styles.zoomBtn} onClick={zoomOut} title="Zoom out">-</button>
                    <button className={styles.zoomBtn} onClick={resetView} title="Fit to view">
                        <FitIcon />
                    </button>
                </div>
            </div>

            {(nodeTypes.length > 0 || relationTypes.length > 0) && (
                <div className={styles.filterRow}>
                    {nodeTypes.map((type) => (
                        <button
                            key={type}
                            className={`${styles.chip} ${graphEntityTypeFilters.includes(type) ? styles.chipActive : ''}`}
                            onClick={() => toggleGraphEntityFilter(type)}
                        >
                            {type}
                        </button>
                    ))}
                    {relationTypes.map((relation) => (
                        <button
                            key={relation}
                            className={`${styles.chip} ${styles.chipRelation} ${graphRelationFilters.includes(relation) ? styles.chipActive : ''}`}
                            onClick={() => toggleGraphRelationFilter(relation)}
                        >
                            {relation}
                        </button>
                    ))}
                    {(graphEntityTypeFilters.length > 0 || graphRelationFilters.length > 0 || graphSearchQuery) && (
                        <button className={styles.clearChip} onClick={clearGraphFilters}>
                            Clear
                        </button>
                    )}
                </div>
            )}

            <div className={styles.canvasWrap} ref={containerRef}>
                {graphData.nodes.length === 0 ? (
                    <div className={styles.emptyGraph}>No nodes match the current filters.</div>
                ) : (
                    <ForceGraph2D
                        ref={fgRef}
                        graphData={graphData}
                        nodeId="id"
                        linkSource="source"
                        linkTarget="target"
                        nodeCanvasObject={paintNode}
                        nodePointerAreaPaint={(node, color, ctx) => {
                            ctx.fillStyle = color
                            ctx.beginPath()
                            ctx.arc(node.x, node.y, 8, 0, 2 * Math.PI)
                            ctx.fill()
                        }}
                        linkColor={(link) =>
                            isNodeDimmed({ id: link.source.id ?? link.source }) &&
                            isNodeDimmed({ id: link.target.id ?? link.target })
                                ? 'rgba(42,40,37,0.08)'
                                : 'rgba(201,150,58,0.45)'
                        }
                        linkDirectionalArrowLength={4}
                        linkDirectionalArrowRelPos={1}
                        linkWidth={1}
                        cooldownTicks={80}
                        onNodeHover={(node) => setHoveredNodeId(node ? node.id : null)}
                        onNodeClick={handleNodeClick}
                        onBackgroundClick={() => setHoveredNodeId(null)}
                        backgroundColor="rgba(0,0,0,0)"
                        width={containerRef.current?.clientWidth}
                        height={420}
                    />
                )}
            </div>
        </motion.section>
    )
}

function resolveCssVar(name) {
    if (typeof window === 'undefined') return '#4a4845'
    if (!name.startsWith('--')) return name
    const value = getComputedStyle(document.documentElement).getPropertyValue(name)
    return value?.trim() || '#4a4845'
}

function SearchIcon() {
    return <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" /></svg>
}

function FitIcon() {
    return <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="15 3 21 3 21 9" /><polyline points="9 21 3 21 3 15" /><line x1="21" y1="3" x2="14" y2="10" /><line x1="3" y1="21" x2="10" y2="14" /></svg>
}
