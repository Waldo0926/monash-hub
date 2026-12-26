/**
 * The reader's own classes, assignments and marks on /school.
 *
 * There are two ways in, and neither goes through this site's server:
 *
 * - the browser extension reads the school's pages in the reader's own signed-in
 *   tabs and answers over window.postMessage (see /extension in the repository).
 *   It keeps its copy itself, this page only shows it
 * - a calendar file the reader picks, kept in localStorage
 */
import { type ClassItem, type TaskItem, readClasses, readTasks } from '~/utils/icalFeed'
import { type RawReads, type SchoolSystem, mergeTasks, readAllocate, readMoodle, readWes } from '~/utils/mySchool'

const KEY = 'mh_school_files'

interface Files {
  classes: ClassItem[]
  tasks: TaskItem[]
}

export function useSchool(zone: Ref<string>) {
  const installed = ref(false)
  const reads = ref<RawReads>({})
  const files = ref<Files>({ classes: [], tasks: [] })

  const allocate = computed(() => readAllocate(reads.value.allocate?.data, zone.value))
  const courses = computed(() => readMoodle(reads.value.moodle?.data, zone.value))
  const wes = computed(() => readWes(reads.value.wes?.data))
  // What Allocate+ says now beats a file picked some time ago
  const classes = computed(() => (allocate.value.classes.length ? allocate.value.classes : files.value.classes))
  const tasks = computed(() => mergeTasks(files.value.tasks, courses.value))

  const ask = (what: 'data' | 'read' | 'forget', system?: SchoolSystem) =>
    window.postMessage({ mhSchool: 'ask', what, system }, window.location.origin)

  function onMessage(event: MessageEvent) {
    if (event.source !== window || event.origin !== window.location.origin) return
    if (event.data?.mhSchool === 'here') ask('data')
    if (event.data?.mhSchool === 'data') {
      installed.value = true
      reads.value = event.data.data ?? {}
    }
  }

  const keep = () => {
    try {
      localStorage.setItem(KEY, JSON.stringify(files.value))
    } catch { /* private mode, or the quota is full */ }
  }

  /** Returns how many classes and tasks the file had. */
  function addFile(text: string): number {
    const isMoodle = /^PRODID:.*Moodle/im.test(text)
    const found = isMoodle ? readTasks(text, zone.value) : readClasses(text, zone.value)
    if (!found.length) return 0
    files.value = isMoodle ? { ...files.value, tasks: found as TaskItem[] } : { ...files.value, classes: found as ClassItem[] }
    keep()
    return found.length
  }

  function forget() {
    files.value = { classes: [], tasks: [] }
    reads.value = {}
    try {
      localStorage.removeItem(KEY)
    } catch { /* nothing was kept */ }
    if (installed.value) ask('forget')
  }

  onMounted(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(KEY) || 'null')
      if (Array.isArray(saved?.classes) && Array.isArray(saved?.tasks)) files.value = saved
    } catch { /* unreadable, start empty */ }
    window.addEventListener('message', onMessage)
    ask('data')
  })
  onBeforeUnmount(() => window.removeEventListener('message', onMessage))

  return { installed, reads, allocate, courses, wes, classes, tasks, files, addFile, forget, read: (system: SchoolSystem) => ask('read', system) }
}
