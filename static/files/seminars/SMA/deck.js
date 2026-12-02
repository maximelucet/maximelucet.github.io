// Math first, so Reveal measures slides with rendered formulas.
renderMathInElement(document.querySelector('.reveal .slides'), {
  delimiters: [
    {left: '$$', right: '$$', display: true},
    {left: '$', right: '$', display: false},
  ],
  throwOnError: false,
});

Reveal.initialize({
  width: 1280, height: 720, margin: 0,
  center: false, hash: true, controls: true, progress: true,
  slideNumber: false, transition: 'fade', transitionSpeed: 'default',
  backgroundTransition: 'fade',
  plugins: [RevealNotes],
});

// Frame numbers: section dividers, title/thanks and appendix are not counted.
const all = [...document.querySelectorAll('.reveal .slides > section')];
const counted = all.filter(s => s.dataset.state !== 'plain' && !s.hasAttribute('data-appendix'));
const total = counted.length;
const footer = document.getElementById('footer');
const fnum = document.getElementById('fnum');

// data-step on the current slide = number of fragment groups shown.
// The generated CSS uses it to drive the SVG animations.
function sync() {
  const s = Reveal.getCurrentSlide();
  if (!s) return;
  const f = Reveal.getIndices().f;
  s.dataset.step = (f === undefined || f === null) ? 0 : f + 1;
  footer.style.opacity = s.dataset.state === 'plain' ? 0 : 1;
  const i = counted.indexOf(s);
  fnum.textContent = i >= 0 ? `${i + 1} / ${total}` : (s.hasAttribute('data-appendix') ? 'Appendix' : '');
}
['ready', 'slidechanged', 'fragmentshown', 'fragmenthidden'].forEach(ev => Reveal.on(ev, sync));

// "Back" buttons show the number of the slide they point to.
document.querySelectorAll('a.backbtn').forEach(btn => {
  const target = document.getElementById(btn.getAttribute('href').replace('#/', ''));
  const k = counted.indexOf(target);
  if (k >= 0) btn.textContent = `↩ Back to slide ${k + 1}`;
});
