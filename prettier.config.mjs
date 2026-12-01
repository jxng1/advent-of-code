export default {
  plugins: ["prettier-plugin-python"],
  printWidth: 88,
  tabWidth: 4,
  overrides: [
    {
      files: "*.py",
      options: {
        parser: "python",
      },
    },
  ],
};
