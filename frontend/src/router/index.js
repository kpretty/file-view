import { createRouter, createWebHistory } from 'vue-router'
import FileUpload from '@/views/FileUpload.vue'
import DataView from '@/views/DataView.vue'
import DataAnalysis from '@/views/DataAnalysis.vue'
import Visualization from '@/views/Visualization.vue'

const routes = [
  {
    path: '/',
    name: 'FileUpload',
    component: FileUpload,
    meta: {
      title: '文件上传'
    }
  },
  {
    path: '/data',
    name: 'DataView',
    component: DataView,
    meta: {
      title: '数据查看'
    }
  },
  {
    path: '/analysis',
    name: 'DataAnalysis',
    component: DataAnalysis,
    meta: {
      title: '数据分析'
    }
  },
  {
    path: '/visualization',
    name: 'Visualization',
    component: Visualization,
    meta: {
      title: '可视化分析'
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  if (to.meta.title) {
    document.title = `${to.meta.title} - 文件查看器`
  }
  next()
})

export default router