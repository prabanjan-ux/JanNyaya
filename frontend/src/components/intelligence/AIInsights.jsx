import React, { useMemo } from 'react'
import { motion } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import { groupEntities, formatDate } from './intelligenceUtils'
import styles from './AIInsights.module.css'

export default function AIInsights() {
    const { document, intelligence, relationships, timeline, graph } = useAppStore()

    const insights = useMemo(() => {
        const grouped = groupEntities(intelligence?.entities || [])

        const primaryParties = [
            ...(grouped.People || []),
            ...(grouped.Organizations || []),
        ]
            .sort((a, b) => (b.confidence || 0) - (a.confidence || 0))
            .slice(0, 3)
            .map((e) => e.text)

        const mainCourt = (grouped.Courts || []).sort(
            (a, b) => (b.confidence || 0) - (a.confidence || 0)
        )[0]?.text

        const sortedEvents = [...(timeline || [])].sort(
            (a, b) => new Date(a.date) - new Date(b.date)
        )
        const timelineRange =
            sortedEvents.length > 0
                ? `${formatDate(sortedEvents[0].date)} - ${formatDate(sortedEvents[sortedEvents.length - 1].date)}`
                : null

        const totalMoney = (intelligence?.money || []).length
        const legalReferenceCount = (intelligence?.citations || []).length

        return {
            documentType: document?.legal_domain || 'Legal Document',
            primaryParties,
            mainCourt,
            totalRelationships: relationships?.length || 0,
            legalReferenceCount,
            totalMoney,
            timelineRange,
            eventCount: sortedEvents.length,
            nodeCount: graph?.nodes?.length || 0,
        }
    }, [document, intelligence, relationships, timeline, graph])

    const rows = [
        { label: 'Document Type', value: insights.documentType },
        {
            label: 'Primary Parties',
            value: insights.primaryParties.length ? insights.primaryParties.join(', ') : 'Not identified',
        },
        { label: 'Main Court', value: insights.mainCourt || 'Not applicable' },
        { label: 'Total Relationships', value: `${insights.totalRelationships} mapped` },
        { label: 'Legal References', value: `${insights.legalReferenceCount} citations found` },
        { label: 'Money Mentioned', value: insights.totalMoney > 0 ? `${insights.totalMoney} amounts` : 'None' },
        {
            label: 'Timeline Span',
            value: insights.timelineRange
                ? `${insights.timelineRange} (${insights.eventCount} events)`
                : 'No dated events',
        },
    ]

    return (
        <section className={styles.panel}>
            <div className={styles.header}>
                <span className={styles.badge}>AI Insights</span>
                <h3>What this document is about</h3>
            </div>

            <div className={styles.grid}>
                {rows.map((row, i) => (
                    <motion.div
                        key={row.label}
                        className={styles.row}
                        initial={{ opacity: 0, y: 6 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: i * 0.03, duration: 0.25 }}
                    >
                        <span className={styles.rowLabel}>{row.label}</span>
                        <span className={styles.rowValue}>{row.value}</span>
                    </motion.div>
                ))}
            </div>
        </section>
    )
}
