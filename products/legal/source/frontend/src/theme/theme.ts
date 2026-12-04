import { createTheme } from '@mantine/core';

export const theme = createTheme({
  primaryColor: 'evolve',
  colors: { evolve: ['#f1f8f3', '#dcefe2', '#bdddc9', '#93c7a8', '#64ad84', '#2a9a64', '#087443', '#065c35', '#154d33', '#153c2c'] },
  focusRing: 'always',
  fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
  headings: {
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
  },
  defaultRadius: 'md',
  components: {
    Button: {
      defaultProps: {
        size: 'sm',
      },
    },
    TextInput: {
      defaultProps: {
        size: 'sm',
      },
    },
    Select: {
      defaultProps: {
        size: 'sm',
      },
    },
  },
});
