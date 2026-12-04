import { ArrowRight, ChevronDown } from 'lucide-react';
import { Button, word, type Language } from '../components/ui';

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
  lang,
  navigate,
}: {
  lang: Language;
  navigate: (screen: string) => void;
}) {
  return (
    <div className="screen-stack flow-home">
      <section className="flow-hero">
        <h1>{word(lang, 'What’s on your mind?', '今日は、何をしよう。')}</h1>
        <Button variant="primary" onClick={() => navigate('conversation')}>
          {word(lang, 'Start a conversation', '会話を始める')}
          <ArrowRight size={18} />
        </Button>
      </section>
      <details className="flow-section flow-growth">
        <summary>
          <span className="flow-growth-label">{word(lang, 'Growth', '成長')}</span>
          <span className="flow-drops" aria-hidden="true">
            {phases.map(([en, , state]) => <span key={en} className={state} />)}
          </span>
          <span className="flow-growth-count" aria-label={word(lang, '2 of 10 official gates passed', '正式Gate 10件中2件通過')}>2 / 10</span>
          <ChevronDown size={16} className="flow-chevron" aria-hidden="true" />
        </summary>
        <div className="flow-growth-detail">
          <p className="flow-snapshot">{word(lang, 'Official gates · snapshot 2026-12-04 · not live', '正式Gate · 2026-12-04時点の記録（自動更新なし）')}</p>
          <p className="flow-snapshot">{word(lang, 'Memory integration PR #649 is separate from this UI.', '記憶の統合PR #649はこのUIと未接続です。')}</p>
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
      </details>
    </div>
  );
}
