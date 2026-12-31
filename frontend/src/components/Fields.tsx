export default function Fields({
  values = {},
  fields,
  action,
  submit,
}: {
  values?: Record<string, string>;
  fields: Record<string, string | string[]>;
  action: string;
  submit: (data: Record<string, string>) => void;
}) {
  return (
    <form
      className="stack"
      onSubmit={(e) => {
        e.preventDefault();
        const data = Object.fromEntries(
          new FormData(e.currentTarget),
        ) as Record<string, string>;
        if (Object.values(data).every((x) => x.trim())) submit(data);
        else alert("Please fill in all fields.");
      }}
    >
      {Object.entries(fields).map(([key, label]) => (
        <label key={key}>
          {typeof label === "string"
            ? label
            : key[0].toUpperCase() + key.slice(1)}
          {Array.isArray(label) ? (
            <select required name={key} defaultValue={values[key]}>
              {label.map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          ) : ["bio", "description", "pitch", "reason"].includes(key) ? (
            <textarea
              required
              name={key}
              defaultValue={values[key]}
              maxLength={500}
            />
          ) : (
           <input
  required
  type={
    key === "email"
      ? "email"
      : key === "password"
        ? "password"
        : "text"
  }
  minLength={key === "password" ? 8 : undefined}
  maxLength={key === "password" ? 128 : 70}
  name={key}
  defaultValue={values[key]}
/>
          )}
        </label>
      ))}
      <button className="primary">{action}</button>
    </form>
  );
}
