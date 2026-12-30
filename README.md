# AngleFables

Angles, triangles, circles, similarity and the unit circle, one puzzle a day. Each puzzle is built around a mistake everyone makes in geometry and trigonometry: adding the legs instead of their squares, using the circumference for the area, scaling an area like a length, mixing up sine and cosine, getting the sign wrong in the second quarter. Each puzzle has four choices; one is right, and each of the other three is exactly what a named mistake produces. It is on the Math Fables shelf, and is built on [FablesCore](https://github.com/Collegeville/FablesCore).

> **Spoiler notice:** the puzzles and their answers are open content, and you're welcome to browse them. Reading ahead will spoil your own fun, so play first: [play AngleFables](https://collegeville.github.io/AngleFables/).

## Concepts

| Concept | Common mistakes |
| --- | --- |
| Triangles (`triangles`) | Adding the two given angles; using 360°; adding the legs for the hypotenuse; forgetting the half in the area; the 30-60-90 ratios |
| Circles (`circles`) | Area versus circumference; forgetting to square the radius; arcs and sectors out of 180°; the angle in a semicircle (Thales); the angle at the center versus the edge |
| Trigonometry (`trigonometry`) | Confusing sin with cos; flipping a ratio; degrees versus radians; sin θ + cos θ = 1 |
| Similarity (`similarity`) | Scaling areas like lengths; k² for volume; adding instead of multiplying |
| Unit circle (`unitcircle`) | Signs by quarter; measuring the reference angle to the y-axis; the second solution in a full turn |
| Mixed (Sunday capstones) | Ladders, a square in a circle, clock hands, shadows and scaled circles |

Every puzzle ends with a one-line moral. Players get two tries. Many puzzles show a small figure, drawn to scale from the puzzle's own numbers.

## Preview

In GitHub Desktop, choose **Repository > Show in Finder** and double-click `index.html`. Add `?date=2026-12-10` to the end of the address to play another day; the bank covers 2026-12-10 through 2027-03-07. To read every puzzle with its answer, explanation and figure, double-click `review.html` instead.

## How the puzzles are made and checked

Nothing is typed as an answer: everything is computed, and computed twice.

- **Templates.** Puzzles come from the templates in `tools/templates.py`: 31 across the five concepts at levels 1 to 3, and 5 Sunday capstones. Each draws a few values from a seeded random stream, works out the right answer by the usual rule, and works out each wrong choice by applying its named mistake. Labels and explanations are written by the templates in plain Unicode (°, π, √3/2), never by a computer algebra printer.
- **The checker.** `tools/check.py` works out every right answer again, independently, with sympy: angles are measured from coordinates, lengths and areas come from sympy's geometry, equations are solved by sympy's solvers, and trig values are sympy's own. It rejects a draw, and draws new values, if the template's answer disagrees with the check, if a wrong choice is secretly right, or if two choices are equal in words or in value. The build prints how many draws each check rejected.
- **Figures.** `tools/figures.py` draws small SVG figures to scale from the same values. They use the page's text color, so they read in light and dark themes, and mark the thing to look at in the game's color.
- **The builder.** `node tools/build-bank.js` (or ask Claude to) plans the weeks, sends every slot to the checker in one batch over stdin, and writes `puzzles/bank.js`. Python 3 is needed, with sympy 1.14.0.
- **Weeks.** Each week takes two templates from each of levels 1, 2 and 3, spread over the concepts, and climbs from Monday to Saturday by difficulty; Sunday is a capstone that mixes several ideas. In the daily track a template returns only after four weeks, with new values, and no two puzzles anywhere in the bank are alike.
- **Difficulty** is scored from the template's level, its reasoning steps and the size of its numbers.
- **The bank** has thirteen weeks of daily puzzles, less the three days before launch (88, from Thursday 2026-12-10 through 2027-03-07) and 103 Unlimited puzzles: three from each template and two from each capstone, across every concept and three levels. `test/fixtures/bank-v1.json` pins the first edition: later editions append weeks and Unlimited puzzles and never change a published puzzle, its ID or its number. The three puzzles laid out for the days before launch are held for 2027-03-22, 23 and 24, which makes 91 daily puzzles in the file. **Every day is filled only through 2027-03-07**; after that, FablesCore replays the collection on days without a new puzzle, until more weeks are added.

To add puzzles: add templates, append a new block of weeks and Unlimited slots after the last ones (as CodeFables' editions do), rebuild, and pin the old bank in a new fixture.

## Publishing

`.github/workflows/publish.yml` runs just after midnight US Central every day, on every push to `main`, and on demand. It installs sympy, runs the tests, builds `dist/` with `tools/build-site.js`, and deploys to GitHub Pages. Only daily puzzles through today are published, so tomorrow's answers cannot be read from the site.

## One-time settings

On the GitHub website, in this repo:

1. **Settings > Pages > Source:** choose **GitHub Actions**.
2. **Settings > Actions > General > Workflow permissions:** tick **Allow GitHub Actions to create and approve pull requests**, so the FablesCore update workflow can open pull requests.

## FablesCore

The `fables-core` folder is a copy of FablesCore (see `fables-core/VERSION`). The **Update FablesCore** workflow checks weekly for a newer release and opens a pull request with it.

## Decisions

- sympy is pinned (1.14.0) so the checker behaves the same on every machine; the bank itself never depends on sympy's printing.
- Angles are in degrees unless a puzzle says radians. Puzzles use real numbers, and √ means the principal (non-negative) root; Help says so once.
- Two tries per puzzle.
- The color is ochre (#a16207): the spec's burnt orange is too close to ScaleFables (#9a3412) and ClapFables (#b45309).

## Tests

`npm test` (Node 20 or later, python3 and sympy). It rebuilds the bank, so every answer is checked again, and checks it matches the committed file; checks the bank against the core's rules; checks that every explanation names the mistake behind each wrong choice, that templates don't repeat within four weeks, that figures are plain SVG, and that the first edition is unchanged; plants errors to show the checker catches them; and checks the published-site build.

## License

Code is under the [MIT License](LICENSE). Documents, written content, images, audio, and video are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); see [LICENSE-CONTENT](LICENSE-CONTENT). © 2026 Michael A. Heroux.

## Image policy

No photos or likenesses of any real person, living or dead, appear in this repo or on anything built from it. All images are created together with Claude, so Michael A. Heroux owns them and they are licensed CC BY 4.0. The only exception is Michael himself: his standard professional portrait and an occasional informal photo. Any other exception needs Michael's explicit approval for that specific case. Future contributors, including AI coding sessions, must follow this policy.
