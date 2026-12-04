import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { Dashboard } from './Dashboard';

describe('quiet home', () => {
  it('keeps one conversation action and collapses the recorded growth details', () => {
    const navigate = vi.fn();
    const { container } = render(<Dashboard lang="ja" navigate={navigate} />);
    fireEvent.click(screen.getByRole('button', { name: '会話を始める' }));
    expect(navigate).toHaveBeenCalledExactlyOnceWith('conversation');
    expect(container.querySelectorAll('button')).toHaveLength(1);
    const details = container.querySelector('details.flow-growth');
    expect(details).not.toBeNull();
    expect(details).not.toHaveAttribute('open');
    expect(screen.getByText('2 / 10')).toBeInTheDocument();
    expect(screen.getByText(/自動更新なし/)).toBeInTheDocument();
    expect(screen.getByText('統合中')).toBeInTheDocument();
  });
});
