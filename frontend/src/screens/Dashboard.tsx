import { ArrowRight, Database, MessageSquare, Settings2, Workflow, Shield, ScanEye } from 'lucide-react';
import { Button, word, type Language } from '../components/ui';
import type { ArkConnection } from '../data/useArk';

// Reviewed development snapshot, not runtime telemetry or a live GitHub query.
const phases = [
  ['Local core', 'ローカル推論', 'done'],
  ['Intelligence', '会話・推論', 'done'],
  ['Learning', '学習・評価', 'pending'],
  ['Memory', '記憶', 'active'],
  ['Tools', 'ツール', 'pending'],
  ['Planning', '計画', 'pending'],
  ['Media', '視覚・音声', 'pending'],
  ['Computer', 'PC操作', 'pending'],
  ['Personal', '個人文脈', 'pending'],
  ['Improvement', '自己改善', 'pending'],
] as const;

export function Dashboard({
  ark,
  demo,
  lang,
  navigate,
}: {
  ark: ArkConnection;
  demo: boolean;
  lang: Language;
  navigate: (screen: string) => void;
}) {
  const { status, connected } = ark;
  const stateLabel = !connected
    ? word(lang, 'Disconnected', '未接続')
    : demo
      ? word(lang, 'Demo · no model', 'Demo · モデルなし')
      : status?.state === 'ready'
        ? status.model?.local_model
          ? word(lang, 'Ready', '準備完了')
          : word(lang, 'Mock · no model', 'Mock · モデルなし')
        : status?.state === 'generating'
          ? word(lang, 'Responding', '応答中')
          : status?.state === 'error'
            ? word(lang, 'Needs attention', '確認が必要')
            : word(lang, 'Connecting', '接続中');
  const links = [
    { id: 'memory', icon: Database, label: word(lang, 'Memory', '記憶') },
    { id: 'agents', icon: Workflow, label: word(lang, 'Plans', '計画') },
    { id: 'tools', icon: Shield, label: word(lang, 'Tools', 'ツール') },
    { id: 'vision', icon: ScanEye, label: word(lang, 'Media', '視覚・音声') },
    { id: 'settings', icon: Settings2, label: word(lang, 'Settings', '設定') },
  ];
  return (
    <div className="screen-stack flow-home">
      <section className="flow-hero">
        <p className="flow-status"><span className={`session-dot ${connected ? '' : 'offline'}`} />{stateLabel}</p>
        <h1>{word(lang, 'What’s on your mind?', '今日は、何をしよう。')}</h1>
        <Button variant="primary" onClick={() => navigate('conversation')}>
          {word(lang, 'Start a conversation', '会話を始める')}
          <ArrowRight size={18} />
        </Button>
      </section>
      <nav className="flow-section flow-links" aria-label={word(lang, 'Workspaces', 'ワークスペース')}>
        {links.map(({ id, icon: Icon, label }) => (
          <button className="flow-link" key={id} onClick={() => navigate(id)}>
            <Icon size={17} />{label}
          </button>
        ))}
      </nav>
      <section className="flow-section">
        <h2>{word(lang, 'Growth', '成長')}</h2>
        <div className="flow-progress">
          <div>
            <div className="flow-count">2 <span>/ 10</span></div>
            <p>{word(lang, 'Official gates passed', '正式Gate通過')}</p>
            <div className="flow-drops" aria-hidden="true">
              {phases.map(([en, , state]) => <span key={en} className={state} />)}
            </div>
            <p className="flow-snapshot">{word(lang, 'Development snapshot · 2026-12-04 · not live', '開発記録 · 2026-12-04 · ライブ値ではありません')}</p>
            <p className="flow-snapshot">{word(lang, 'Memory integration PR #649 is separate from this UI.', '記憶の統合PR #649はこのUIと未接続です。')}</p>
          </div>
          <ol className="flow-phases">
            {phases.map(([en, ja, state], index) => (
              <li className={state} key={en}>
                <span>{String(index + 1).padStart(2, '0')}</span>
                <span>{word(lang, en, ja)}</span>
                <span>{state === 'done' ? 'PASS' : state === 'active' ? word(lang, 'Integrating', '統合中') : word(lang, 'Pending gate', 'Gate未通過')}</span>
              </li>
            ))}
          </ol>
        </div>
      </section>
      <section className="flow-section">
        <h2>{word(lang, 'Recent', '最近の会話')}</h2>
        {demo ? <p className="muted">{word(lang, 'Demo · no real conversation history', 'Demo · 実際の会話履歴なし')}</p> : status?.messages.length ? (
          <ul className="flow-activity">
            {status.messages.slice(-3).map((message, index) => (
              <li key={index}><MessageSquare size={16} /><span>{message.content.slice(0, 140)}</span></li>
            ))}
          </ul>
        ) : <p className="muted">{word(lang, 'No conversation yet.', 'まだ会話はありません。')}</p>}
      </section>
    </div>
  );
}
