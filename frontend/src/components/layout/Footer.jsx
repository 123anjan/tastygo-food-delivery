export default function Footer() {
  return (
    <footer className="border-t border-gray-100 bg-white py-6 text-center text-sm text-gray-500">
      <p>© {new Date().getFullYear()} TastyGo. Made with React & Django.</p>
      <p className="mt-1">
        Food photos:{" "}
        <a href="https://www.themealdb.com/" target="_blank" rel="noreferrer" className="underline">
          TheMealDB
        </a>{" "}
        and{" "}
        <a href="https://unsplash.com/license" target="_blank" rel="noreferrer" className="underline">
          Unsplash
        </a>
        .
      </p>
    </footer>
  );
}
