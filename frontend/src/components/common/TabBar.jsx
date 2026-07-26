import React from 'react'
import { useAppStore } from '../../store/useAppStore'
import styles from './TabBar.module.css'

const TABS = [
    { id: 'summary', label: 'Summary', icon: <DocIcon /> },
    { id: 'intelligence', label: 'Intelligence', icon: <NetworkIcon /> },
    { id: 'chat', label: 'Ask AI', icon: <ChatIcon /> },
]

export default function TabBar() {
    const { activeTab, setActiveTab } = useAppStore()

    return (
        <nav className={styles.tabBar}>
            {TABS.map(tab => (
                <button
                    key={tab.id}
                    className={`${styles.tab} ${activeTab === tab.id ? styles.active : ''}`}
                    onClick={() => setActiveTab(tab.id)}
                >
                    <span className={styles.icon}>{tab.icon}</span>
                    <span>{tab.label}</span>
                </button>
            ))}
        </nav>
    )
}

function DocIcon() {
    return <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /><polyline points="10 9 9 9 8 9" /></svg>
}

function NetworkIcon() {
    return <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><circle cx="5" cy="6" r="2.4" /><circle cx="19" cy="6" r="2.4" /><circle cx="12" cy="18" r="2.4" /><line x1="7.1" y1="7.1" x2="10.2" y2="16.2" /><line x1="16.9" y1="7.1" x2="13.8" y2="16.2" /><line x1="7.4" y1="6" x2="16.6" y2="6" /></svg>
}

function ChatIcon() {
    return <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" /></svg>
}
