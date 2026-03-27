import { motion } from "framer-motion";
import { Link } from "react-router-dom";

export default function Landing() {
  return (
    <div className="landing">
      <motion.div
        className="landing__hero glass-panel"
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45 }}
      >
        <p className="landing__eyebrow">Нижнекамск · InkScale NK</p>
        <h1 className="landing__title">Цена тату без сюрпризов</h1>
        <p className="landing__sub">
          Ориентировочная вилка за полминуты: зона, размер, стиль — остальное мы посчитали.
        </p>
        <Link to="/calc" className="btn btn--primary landing__cta">
          Рассчитать свою идею
        </Link>
        <div className="landing__links">
          <Link to="/master" className="link-muted">
            Кабинет мастера
          </Link>
          <span className="dot-sep">·</span>
          <Link to="/admin" className="link-muted">
            Мониторинг данных
          </Link>
        </div>
      </motion.div>
    </div>
  );
}
