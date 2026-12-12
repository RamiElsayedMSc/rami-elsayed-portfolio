// Draw once at the canvas's intrinsic resolution. CSS scales the finished image.
function drawExperienceBackdrop(canvas) {
  const context = canvas?.getContext('2d');
  if (!context) return;

  const ringCount = 154;
  const fullTurn = 2 * Math.PI;
  const centreX = canvas.width / 2;
  const centreY = canvas.height / 2;
  context.lineWidth = 2;

  for (let index = 0; index < ringCount; index++) {
    const angle = (index * fullTurn) / ringCount;
    // Three lobes define the outline. Two twists tilt the individual rings.
    const lobe = 3 * angle;
    const twist = Math.sin(2 * angle);
    const radius = 275 + 67 * Math.cos(lobe);
    const x = centreX + radius * Math.cos(angle);
    const y = centreY + 0.76 * radius * Math.sin(angle) - 100 * Math.sin(2 * angle + 0.5);
    const ringHeight = 70 + 43 * Math.sin(lobe);
    const hue = 199 + 18 * Math.sin(angle);
    const lightness = 65 + 13 * Math.cos(angle);

    context.beginPath();
    context.ellipse(x, y, 132, ringHeight, angle + 0.65 * twist, 0, fullTurn);
    context.strokeStyle = `hsla(${hue}, 95%, ${lightness}%, 0.83)`;
    context.stroke();
  }
}

drawExperienceBackdrop(document.querySelector('#experience canvas'));
