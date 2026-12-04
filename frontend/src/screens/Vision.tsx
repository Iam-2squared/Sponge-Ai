import { useState } from 'react';
import { Camera, Eye, LockKeyhole, Mic, Monitor, Volume2 } from 'lucide-react';
import {
  Badge,
  Button,
  EmptyState,
  Panel,
  word,
  type Language,
} from '../components/ui';
import './workspaces.css';

export function Vision({ demo, lang }: { demo: boolean; lang: Language }) {
  const [mode, setMode] = useState<'visual' | 'voice'>('visual');
  return (
    <div className="quiet-workspace quiet-media">
      <p className="quiet-demo"><LockKeyhole size={15} /> <span>{word(lang, 'No capture', 'キャプチャなし')}</span> · {word(lang, 'Devices disconnected', 'デバイス未接続')}</p>
      <div className="quiet-media-tabs" aria-label={word(lang, 'Input type', '入力の種類')}>
        <button aria-pressed={mode === 'visual'} onClick={() => setMode('visual')}><Eye size={21} />{word(lang, 'Visual', '画像・画面')}</button>
        <button aria-pressed={mode === 'voice'} onClick={() => setMode('voice')}><Mic size={21} />{word(lang, 'Voice', '音声')}</button>
      </div>
      <section className="quiet-media-stage">
        {mode === 'visual' ? <>
          <Eye size={44} strokeWidth={1.2} />
          <h2>{word(lang, 'Visual input', '画像・画面')}</h2>
          <p>{word(lang, 'Not connected', '未接続')}</p>
          <div className="quiet-media-actions">
            <Button disabled><Camera size={16} />{word(lang, 'Camera', 'カメラ')}</Button>
            <Button disabled><Monitor size={16} />{word(lang, 'Screen', '画面')}</Button>
          </div>
        </> : <>
          <Mic size={44} strokeWidth={1.2} />
          <h2>{word(lang, 'Voice input & output', '音声入出力')}</h2>
          <p>{word(lang, 'Not connected', '未接続')}</p>
          <div className="quiet-media-actions">
            <Button disabled><Mic size={16} />{word(lang, 'Start microphone', 'マイクを開始')}</Button>
            <Button disabled><Volume2 size={16} />{word(lang, 'Test voice', '音声をテスト')}</Button>
          </div>
        </>}
      </section>
      <details className="quiet-disclosure"><summary>{word(lang, 'Observation history', '観測履歴')}</summary>
      <Panel
        title={word(lang, 'Observation history', '観測履歴')}
        eyebrow={demo ? 'DEMO OBSERVATIONS' : 'OBSERVATIONS'}
        action={<Badge>{demo ? 'Demo' : word(lang, 'Unavailable', '利用不可')}</Badge>}
      >
        {demo ? (
          <div className="ws-observations">
            <article className="list-row ws-observation">
              <span className="ws-record-icon">
                <Monitor size={19} />
              </span>
              <div className="ws-record-copy">
                <strong>{word(lang, 'Screen summary example', '画面要約のサンプル')}</strong>
                <p className="muted">
                  {word(
                    lang,
                    'A code editor and project notes. Example text supplied by the UI fixture.',
                    'コードエディタとプロジェクトメモ。UIサンプルとして用意された説明文です。',
                  )}
                </p>
                <span className="mono muted">fixture://vision/screen-summary</span>
              </div>
              <Badge>Demo</Badge>
            </article>
            <article className="list-row ws-observation">
              <span className="ws-record-icon">
                <Mic size={19} />
              </span>
              <div className="ws-record-copy">
                <strong>
                  {word(lang, 'Voice transcript example', '音声文字起こしのサンプル')}
                </strong>
                <p className="muted">
                  {word(
                    lang,
                    '“Show my project overview.” No audio was recorded or processed.',
                    '「プロジェクトの概要を見せて」。音声の録音・処理は行っていません。',
                  )}
                </p>
                <span className="mono muted">fixture://voice/transcript</span>
              </div>
              <Badge>Demo</Badge>
            </article>
            <p className="demo-note">
              {word(
                lang,
                'These are static examples, not observations of this device.',
                'このデバイスを観測した内容ではなく、静的なサンプルです。',
              )}
            </p>
          </div>
        ) : (
          <EmptyState
            title={word(lang, 'No observation source connected', '観測ソースは未接続です')}
            icon={<Eye size={24} />}
          >
            {word(
              lang,
              'Future adapters must expose source, retention and consent state before any capture begins.',
              '将来のAdapterでは、キャプチャ開始前にソース・保存方針・同意状態を明示します。',
            )}
          </EmptyState>
        )}
      </Panel>
      </details>
    </div>
  );
}
