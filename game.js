// AngleFables: a daily geometry and trigonometry puzzle built around the mistakes people really make.
// Built on FablesCore: this file supplies the settings, the puzzle renderer and the checker.

(function () {
  const LETTERS = ['A', 'B', 'C', 'D'];

  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'class') node.className = v;
      else if (k === 'onclick') node.addEventListener('click', v);
      else if (k === 'disabled') node.disabled = true;
      else node.setAttribute(k, v);
    }
    for (const c of children.flat()) if (c != null && c !== false) node.append(c);
    return node;
  }

  // A figure is a small SVG made by tools/figures.py from the puzzle's own values, at build time.
  function figure(puzzle) {
    if (!puzzle.figure) return null;
    const box = el('div', { class: 'an-figure' });
    box.innerHTML = puzzle.figure.svg;
    return box;
  }

  function render(puzzle, area, play) {
    area.append(
      el('p', { class: 'an-prompt' }, puzzle.prompt),
      ...[figure(puzzle)].filter(Boolean), // a puzzle with no figure adds nothing (append would print "null")
      el('ul', { class: 'an-options', 'aria-label': 'Four choices' }, puzzle.choices.map((text, i) => {
        const tried = play.answers.includes(i);
        const reveal = play.done && i === puzzle.answer;
        return el('li', {}, el('button', {
          type: 'button',
          class: ['an-option', reveal && 'is-answer', tried && !reveal && 'tried'].filter(Boolean).join(' '),
          disabled: play.done || tried,
          'aria-label': `Choice ${LETTERS[i]}: ${text}${reveal ? ', the answer' : tried ? ', already tried' : ''}`,
          onclick: () => play.submit(i),
        }, el('span', { class: 'an-letter', 'aria-hidden': 'true' }, LETTERS[i]), el('span', { class: 'an-text' }, text)));
      })));
  }

  Fables.start({
    game: {
      id: 'anglefables',
      name: 'AngleFables',
      tagline: 'Angles, triangles, circles, and the slips that tip them',
      icon: 'icons/icon.svg',
      color: '#a16207',
      colorDark: '#fde047',
      year: 2026,
      maxAttempts: 2,
      url: 'https://collegeville.github.io/AngleFables/',
      feedbackUrl: 'https://github.com/Collegeville/AngleFables/issues/new?title=Puzzle%20{id}%20({serial})', // problem reports, from every puzzle
      version: window.ANGLEFABLES_BANK.version, // stamped by the publish; none when opened from disk
      conceptLabels: {
        triangles: 'Triangles',
        circles: 'Circles',
        trigonometry: 'Trigonometry',
        similarity: 'Similarity',
        unitcircle: 'Unit circle',
        mixed: 'Mixed',
      },
      help: `
        <h2>How to play</h2>
        <p>Each day brings one question about angles, triangles, circles or trigonometry, with four choices. One is right. Each of the other three is exactly what a common mistake gives: adding the legs instead of their squares, using the circumference for the area, mixing up sine and cosine.</p>
        <p>You get two tries. Afterwards you see why the right answer is right, which mistake led to each wrong choice, and a one-line moral. Every answer was worked out twice, once by the usual rule and once by a computer algebra check from coordinates.</p>
        <p>Figures are drawn to scale from the puzzle's own numbers. Angles are in degrees unless a puzzle says radians. Puzzles use real numbers unless they say otherwise, and √ always means the principal (non-negative) root.</p>
        <p>AngleFables is part of the Fables family of games, which keep people sharp at the skills AI now does quickly, so they can still judge its work.</p>`,
      about: `
        <h2>Why these puzzles</h2>
        <p>AngleFables is a daily puzzle about geometry and trigonometry. Each one is built around a mistake that people make all the time, and the wrong choices are exactly what those mistakes produce.</p>
        <h2>Why now</h2>
        <p>A calculator or an AI tool will hand you sin 60, an area or a height in an instant, and get it wrong just as fast if the units, the formula or the triangle are wrong. Knowing roughly what the answer should be is how you catch it.</p>
        <h2>What you'll learn</h2>
        <ol>
          <li><strong>Triangles:</strong> angles add to 180°, and Pythagoras adds squares, not sides.</li>
          <li><strong>Circles:</strong> area squares the radius; arcs and sectors are a share of the whole.</li>
          <li><strong>Trigonometry:</strong> name the sides from the angle, and know your special triangles.</li>
          <li><strong>Similarity:</strong> scale lengths by k, areas by k², volumes by k³.</li>
          <li><strong>The unit circle:</strong> cos is x, sin is y, and the quarter sets the sign.</li>
        </ol>`,
    },

    bank: window.ANGLEFABLES_BANK,
    render,
    check(puzzle, answer) {
      return answer === puzzle.answer ? { correct: true, mark: 'hit' } : { correct: false, mark: 'miss' };
    },
  });
})();
