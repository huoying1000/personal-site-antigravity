/** The tail represents ownership of the GPU, including cancellation cleanup. */
export function createSerialQueue() {
  let tail = Promise.resolve();
  return {
    async run(operation) {
      const previous = tail;
      let release;
      tail = new Promise(resolve => { release = resolve; });
      await previous;
      try {
        return await operation();
      } finally {
        release();
      }
    },
  };
}
