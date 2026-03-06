export function PlaceholderPublicPage() {
  return (
    <div className="p-8">
      <h1 className="text-2xl font-semibold">CMMS Portal</h1>
      <p className="mt-2 text-gray-600">Placeholder public route (landing).</p>
      <a href="/protected" className="mt-4 inline-block text-blue-600 underline">
        Go to protected stub
      </a>
    </div>
  )
}
