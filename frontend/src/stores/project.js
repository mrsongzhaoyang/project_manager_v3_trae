import { defineStore } from 'pinia';
import { ref } from 'vue';
import * as api from '@/api/services';
import { PROJECT_STATUS_LABEL } from '@/utils/labels';

function normalizeProject(p) {
  return {
    id: p.id,
    name: p.name,
    description: p.description || '',
    status: p.status,
    statusLabel: p.status_label || PROJECT_STATUS_LABEL[p.status] || p.status,
    memberCount: p.member_count ?? 0,
    memberNames: Array.isArray(p.member_names) ? p.member_names : [],
    /** @type {'super_admin'|'project_admin'|'member'|undefined|null} */
    myProjectRole: p.my_project_role ?? null,
    updatedAt: api.formatDateOnly(p.updated_at),
    ownerId: p.owner_id,
  };
}

export const useProjectStore = defineStore('project', () => {
  const list = ref([]);
  const loading = ref(false);

  async function fetchProjects(params = {}) {
    loading.value = true;
    try {
      const data = await api.fetchProjects(params);
      const rows = data.results ?? data;
      list.value = Array.isArray(rows) ? rows.map(normalizeProject) : [];
    } finally {
      loading.value = false;
    }
  }

  function getById(id) {
    const n = Number(id);
    return list.value.find((p) => Number(p.id) === n);
  }

  async function fetchDetail(id) {
    const raw = await api.fetchProjectDetail(id);
    return normalizeProject(raw);
  }

  async function create(payload) {
    const body = {
      name: payload.name,
      description: payload.description || '',
      status: payload.status || 'planning',
      project_admin_username: (payload.project_admin_username || '').trim(),
    };
    const raw = await api.createProjectApi(body);
    const item = normalizeProject(raw);
    list.value.unshift(item);
    return item.id;
  }

  async function patchProject(id, patch) {
    const raw = await api.patchProjectApi(id, patch);
    const item = normalizeProject(raw);
    const idx = list.value.findIndex((x) => Number(x.id) === Number(id));
    if (idx !== -1) list.value[idx] = item;
    return item;
  }

  async function inviteMember(projectId, body) {
    await api.inviteProjectMemberApi(projectId, body);
  }

  async function deleteProject(id) {
    await api.deleteProjectApi(id);
    list.value = list.value.filter((x) => Number(x.id) !== Number(id));
  }

  return { list, loading, fetchProjects, fetchDetail, getById, create, patchProject, inviteMember, deleteProject };
});
