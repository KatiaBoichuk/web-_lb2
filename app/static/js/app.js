
const els = {
  grid: document.getElementById('coursesGrid'),
  tmpl: document.getElementById('courseCardTmpl'),
  searchForm: document.getElementById('searchForm'),
  q: document.getElementById('q'),
  levelFilter: document.getElementById('levelFilter'),
  sortBy: document.getElementById('sortBy'),
  resetBtn: document.getElementById('resetBtn'),
  openCreate: document.getElementById('openCreate'),
  panel: document.getElementById('formPanel'),
  form: document.getElementById('courseForm'),
  id: document.getElementById('courseId'),
  title: document.getElementById('title'),
  category: document.getElementById('category'),
  durationMin: document.getElementById('durationMin'),
  level: document.getElementById('level'),
  tags: document.getElementById('tags'),
  cancelBtn: document.getElementById('cancelBtn'),
  a11yStatus: document.getElementById('a11yStatus'),
  err: {
    title: document.getElementById('err-title'),
    category: document.getElementById('err-category'),
    durationMin: document.getElementById('err-durationMin'),
    level: document.getElementById('err-level'),
    tags: document.getElementById('err-tags')
  }
};


const Api = {
  storageKey: 'courses',
  
  async list() {
    const cached = localStorage.getItem(this.storageKey);
    if (cached) return JSON.parse(cached);
    const res = await fetch('http://127.0.0.1:8003/data.json', { cache: 'no-store' });
    if (!res.ok) throw new Error('Failed to fetch data.json');
    const data = await res.json();
    localStorage.setItem(this.storageKey, JSON.stringify(data));
    return data;
  },
  
  async saveAll(courses) {
    localStorage.setItem(this.storageKey, JSON.stringify(courses));
    return courses;
  }
};


const state = {
  courses: /** @type {Array<Course>} */ ([]),
  view:   /** current UI filters */ { q: '', level: '', sortBy: 'durationAsc' }
};

/**
 * @typedef Course
 * @prop {string} id
 * @prop {string} title
 * @prop {string} category
 * @prop {number} durationMin
 * @prop {'beginner'|'intermediate'|'advanced'} level
 * @prop {string[]} tags
 */


function uid() {
  return 'c' + Math.random().toString(36).slice(2, 9);
}


function parseTags(str) {
  return (str || '')
    .split(',')
    .map(s => s.trim())
    .filter(Boolean);
}


function tagsToString(tags) {
  return (tags || []).join(', ');
}


const sorters = {
  durationAsc: (a,b) => a.durationMin - b.durationMin,
  durationDesc: (a,b) => b.durationMin - a.durationMin,
  titleAsc: (a,b) => a.title.localeCompare(b.title, 'uk'),
  titleDesc: (a,b) => b.title.localeCompare(a.title, 'uk')
};


function render() {
  const { q, level, sortBy } = state.view;
  const normQ = q.trim().toLowerCase();

  /** filter + search */
  const list = state.courses.filter(c => {
    const matchesLevel = !level || c.level === level;
    const hay = (c.title + ' ' + c.tags.join(' ')).toLowerCase();
    const matchesQ = !normQ || hay.includes(normQ);
    return matchesLevel && matchesQ;
  }).sort(sorters[sortBy]);

  els.grid.innerHTML = '';
  if (!list.length) {
    els.grid.innerHTML = `<p class="muted">Нічого не знайдено.</p>`;
    return;
  }

  for (const c of list) {
    const node = els.tmpl.content.firstElementChild.cloneNode(true);
    node.querySelector('.card-title').textContent = c.title;
    node.querySelector('.meta').textContent = `ID: ${c.id}`;
    node.querySelector('.category').textContent = c.category;
    node.querySelector('.duration').textContent = `${c.durationMin} хв`;
    node.querySelector('.level').textContent = c.level;
    node.querySelector('.tags').textContent = tagsToString(c.tags);
    node.querySelector('.edit').addEventListener('click', () => openForm(c));
    node.querySelector('.delete').addEventListener('click', () => onDelete(c.id));
    els.grid.appendChild(node);
  }
}


function openForm(course = null) {
  els.panel.hidden = false;
  if (course) {
    els.id.value = course.id;
    els.title.value = course.title;
    els.category.value = course.category;
    els.durationMin.value = String(course.durationMin);
    els.level.value = course.level;
    els.tags.value = tagsToString(course.tags);
    announce(`Редагування курсу ${course.title}`);
  } else {
    els.form.reset();
    els.id.value = '';
    announce('Створення нового курсу');
  }
  els.title.focus();
}

function closeForm() {
  els.panel.hidden = true;
  els.form.reset();
  clearErrors();
}


function announce(msg) {
  els.a11yStatus.textContent = '';
  // delay ensures SR announces repeated messages
  setTimeout(() => (els.a11yStatus.textContent = msg), 50);
}


function setError(field, message) {
  const id = field.id;
  els.err[id]?.setAttribute('role','alert');
  els.err[id].textContent = message || '';
  field.setAttribute('aria-invalid', message ? 'true' : 'false');
}


function clearErrors() {
  Object.values(els.err).forEach(e => e.textContent = '');
  [els.title, els.category, els.durationMin, els.level, els.tags]
    .forEach(f => f.removeAttribute('aria-invalid'));
}


function validateForm() {
  clearErrors();
  let ok = true;

  const title = els.title.value.trim();
  if (title.length < 2) { setError(els.title, 'Мінімум 2 символи'); ok = false; }

  const category = els.category.value.trim();
  if (!category) { setError(els.category, 'Вкажіть категорію'); ok = false; }

  const durationMin = Number(els.durationMin.value);
  if (!Number.isFinite(durationMin) || durationMin < 1) {
    setError(els.durationMin, 'Вкажіть число ≥ 1'); ok = false;
  }

  const level = els.level.value;
  if (!level) { setError(els.level, 'Оберіть рівень'); ok = false; }

  const tags = parseTags(els.tags.value);

  if (!ok) return { ok: false };
  /** @type {Course} */
  const data = {
    id: els.id.value || uid(),
    title, category, durationMin, level, tags
  };
  return { ok: true, data };
}


async function onInit() {
  try {
    state.courses = await Api.list();
    render();
  } catch (e) {
    els.grid.innerHTML = `<p class="muted">Помилка завантаження даних.</p>`;
    console.error(e);
  }
}

function onSearchSubmit(ev) {
  ev.preventDefault();
  state.view.q = els.q.value;
  render();
}

function onFilterChange() {
  state.view.level = els.levelFilter.value;
  state.view.sortBy = els.sortBy.value;
  render();
}

function onReset() {
  els.q.value = '';
  els.levelFilter.value = '';
  els.sortBy.value = 'durationAsc';
  state.view = { q: '', level: '', sortBy: 'durationAsc' };
  render();
}

async function onDelete(id) {
  if (!confirm('Видалити курс?')) return;
  state.courses = state.courses.filter(c => c.id !== id);
  await Api.saveAll(state.courses);
  render();
  announce('Курс видалено');
}

async function onSubmit(ev) {
  ev.preventDefault();
  const { ok, data } = validateForm();
  if (!ok) {
    announce('Виправте помилки форми');
    return;
  }
  const idx = state.courses.findIndex(c => c.id === data.id);
  if (idx >= 0) state.courses[idx] = data;
  else state.courses.push(data);

  await Api.saveAll(state.courses);
  render();
  closeForm();
  announce('Курс збережено');
}


els.searchForm.addEventListener('submit', onSearchSubmit);
els.levelFilter.addEventListener('change', onFilterChange);
els.sortBy.addEventListener('change', onFilterChange);
els.resetBtn.addEventListener('click', onReset);
els.openCreate.addEventListener('click', () => openForm());
els.cancelBtn.addEventListener('click', closeForm);
els.form.addEventListener('submit', onSubmit);

onInit();
