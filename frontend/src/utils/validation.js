export const LIMITS = {
  passwordMin: 8,
  passwordMax: 128,
  nameMax: 100,
  emailMax: 255,
  priceMax: 1_000_000,
  sqftMax: 10_000,
  yearMin: 1800,
  addressMin: 3,
  addressMax: 200,
  descriptionMax: 200,
  unitMax: 10,
  imageMb: 5,
};

export const IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"];

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const PHONE_RE = /^\+?[0-9][0-9 -]{5,18}[0-9]$/;

const isBlank = (value) => value === undefined || value === null || String(value).trim() === "";

const checkInteger = (value, min, max, label) => {
  const n = Number(value);
  if (isBlank(value) || !Number.isInteger(n)) return `${label} must be a whole number`;
  if (n < min || n > max) return `${label} must be between ${min.toLocaleString()} and ${max.toLocaleString()}`;
  return null;
};

const compact = (errors) => Object.fromEntries(Object.entries(errors).filter(([, v]) => v));

export const validateUser = ({ email, password, firstName, lastName, phone }, { passwordRequired }) =>
  compact({
    email:
      isBlank(email) || !EMAIL_RE.test(email.trim())
        ? "Enter a valid email address"
        : email.length > LIMITS.emailMax
          ? "Email is too long"
          : null,
    password:
      isBlank(password) && !passwordRequired
        ? null
        : (password ?? "").length < LIMITS.passwordMin || password.length > LIMITS.passwordMax
          ? `Password must be ${LIMITS.passwordMin}-${LIMITS.passwordMax} characters`
          : null,
    first_name: (firstName ?? "").length > LIMITS.nameMax ? `First name is too long (max ${LIMITS.nameMax})` : null,
    last_name: (lastName ?? "").length > LIMITS.nameMax ? `Last name is too long (max ${LIMITS.nameMax})` : null,
    phone: !isBlank(phone) && !PHONE_RE.test(phone.trim()) ? "Phone may contain digits, spaces, + and - (7-20 chars)" : null,
  });

export const validateProperty = (form) => {
  const year = new Date().getFullYear();
  const address = (form.address ?? "").trim();
  const description = (form.description ?? "").trim();
  const unit = (form.unit_number ?? "").trim();
  return compact({
    address:
      address.length < LIMITS.addressMin || address.length > LIMITS.addressMax
        ? `Address must be ${LIMITS.addressMin}-${LIMITS.addressMax} characters`
        : null,
    unit_number: !unit || unit.length > LIMITS.unitMax ? `Unit must be 1-${LIMITS.unitMax} characters` : null,
    description:
      !description || description.length > LIMITS.descriptionMax
        ? `Description must be 1-${LIMITS.descriptionMax} characters`
        : null,
    price: checkInteger(form.price, 1, LIMITS.priceMax, "Price"),
    square_feet: checkInteger(form.square_feet, 1, LIMITS.sqftMax, "Square feet"),
    year_built: checkInteger(form.year_built, LIMITS.yearMin, year, "Year built"),
  });
};

export const splitImages = (files) => {
  const maxBytes = LIMITS.imageMb * 1024 * 1024;
  const accepted = [];
  const rejected = [];
  for (const file of files) {
    if (!IMAGE_TYPES.includes(file.type)) rejected.push(`${file.name}: only JPG, PNG or WEBP`);
    else if (file.size > maxBytes) rejected.push(`${file.name}: larger than ${LIMITS.imageMb}MB`);
    else accepted.push(file);
  }
  return { accepted, rejected };
};

export const firstError = (errors) => Object.values(errors)[0] ?? null;
