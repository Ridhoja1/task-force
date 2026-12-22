// Minimal 6-word control arm ("Be brief.") for honest benchmarking vs spec-ops.
module.exports = ({ vars }) => {
  return `Be brief. Answer directly with zero filler.\n\n${vars.task}`;
};
